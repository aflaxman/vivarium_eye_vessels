# Joining the vessels and the camera: defaults, documents, the guide

`WT` = `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/joined` is a worktree of the package in which two pieces of work were merged that were made side by side: the vessels (side trees by one rule for every size, a superficial bed in lines, drawn vessels that wind and thin) and the
OCTA instrument (gaps, held and wide background, fade, drift of the eye, the preset `plex_3mm_matched`). Their reports: `VESSELS` = `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/vessels_2/REPORT_CODE.md` (and `REPORT_TESTS_A.md`, `REPORT_TESTS_B.md` beside it, and of the first hand-over
`.../package_v2/vessels/REPORT.md`), `CAMERA` = `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/instrument_2/REPORT.md` (and `.../package_v2/instrument/REPORT.md`). `HOME` = `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/join`:
this brief, `FACTS.md` (what was measured on the pictures, for the documents), `work/` for your own scripts (small; the disk is nearly full: check `df -m`, large temporary files go to `/dev/shm`).

Three hands work at the same time in `WT`, each on files of its own.

## Hand 1: the command and the shipped specification

Files: `src/vivarium_eye_vessels/octa/dataset.py`, `src/vivarium_eye_vessels/model_specifications/model_spec.yaml`, `src/vivarium_eye_vessels/vnv/capillary_report.py` (only if 4 asks for it), and their tests.

1. **`octa_dataset` makes the new pictures by default.** An eye that the command grows is built with side trees unless its params say `side_trees: 0` in the section `capillaries`; `--presets` is `plex_3mm_matched` and `--fields` is `fovea` where they are not given (`write_dataset` and `scene_of` have the same defaults, by one place in the code). `octa_dataset OUT --eyes 0-9` is then a whole command.
   `PARAMS["side_trees"]` of the beds stays 0, and `capillaries.network` and a simulation build what they built. `run.json`, `dataset.json` and the README of a data set say what was built, as they do now. The help of the command says both defaults and how to have the older bed.
2. **The shipped model specification** gets `capillaries: {side_trees: 1}` in the section `retinal_vasculature`, with a comment like its neighbours: whoever lists a field there gets the new beds. It still lists no field, and the two result files of a run stay the bytes that they are (a test holds that).
3. **Sentences of `octa/dataset.py` that are no longer so**: the data dictionary of the node and segment tables (`tree_node`, `tree_segment`, `_DRAWN_BY_THE_RULE`; VESSELS has better words), what the README of a data set says of side trees (that the numbers are start values, that nobody judged a picture, that no measurement was made: now see `FACTS.md`), and the known misses, which are findings on other networks and another preset: say of which.
   Of a data set with side trees under `plex_3mm_matched` the README says in a few plain sentences what `FACTS.md` says: chosen against five published pictures, seen alone taken for real about as often as not, side by side told apart, the readers were AI vision models, what still differs. A test holds these sentences against `docs/validation.md`, as the module does it for others: agree the heading with hand 2 ("7.9 Pictures of the new beds beside published pictures").
   Shorten where you can: the README of a data set has grown long; no rule of `CLAUDE.md` about it is to be broken by that.
4. `vnv_capillary_report` builds without side trees, as its documents say, whatever a default is: see that it says so, and that it still does.
5. End to end, once, kept as `HOME/work/end_to_end.txt`: `octa_dataset` with nothing but `--eyes 12` into `/dev/shm`: seconds and megabytes, that the README's lines of code run, that a second run into the same directory changes nothing.

## Hand 2: the documents

Files: `docs/model.md`, `docs/validation.md`, `README.rst`, `CHANGELOG.rst`.

1. `docs/model.md`: section 12 where a rule of the beds changed (12.2 `sheet_level` and the layers that belong to side trees; 12.4 what `tree_node` means where the drawn vessels wind; 12.5 the table of the parameters and its counts; 12.6 the drawn vessels under side trees; 12.7 to 12.12 what they do under side trees; 12.14), and **12.15 written anew and shorter**: "Side trees and a bed in lines" (keep the bold words and phrases that tests look for, or change the tests with them: `tests/test_octa_dataset.py`,
   `tests/test_documents.py` say which). The old generator goes out of the text; its history is in git. Section 9 and 10 (what is not modelled, known differences), 11 (performance) and 13 where it says what side trees are not.
2. `docs/validation.md`: a new section 7.9 "Pictures of the new beds beside published pictures" from `FACTS.md`, whole and plain, with the limits; 1 (the five articles among the real data and their terms, if the camera's hand has not done it); 3.9 and 7.7, 7.8 where they say that nothing was measured or judged with side trees; 6.5.
3. `README.rst`: what the package makes now, the shortest command that writes the new pictures, counts. No picture is added.
4. `CHANGELOG.rst`: one entry for the whole change in the unreleased part (vessels and camera together, what changed for whoever used `side_trees` before, what did not change), in place of what the two pieces of work left there.
5. The counts of tests in `docs/` come last: collect the suite when hands 1 and 3 say that they are done, or write them so that one command of yours sets them (`HOME/work/set_counts.py`), which is run once more at the end.

Voice: plain short sentences; what is so and what is not; a number only with what it is of. No sentence about how the work was organised, no name of a tool or of a person; readers are "AI vision models". Do not make the documents longer than they are now: what the new text adds, old text about the old generator and about work under way gives.

## Hand 3: the guide `CLAUDE.md`

`CLAUDE.md` has 300 KB. Every session that opens the repository reads it whole, before any work: that is its cost, and most of it stands in `docs/` as well. **Write it anew with at most 35 KB**, as the guide of somebody who works in this repository: what the package is (now, with the new beds and the seventh preset), the commands (tests as one and as three processes with their counts, formatting, running, data sets, validation), the map of the code (a line or two for every module, what may import what),
the interfaces and invariants that a change must not break, the rules (what is validated how and what is not to be done; the beds; the data sets; the instrument; **the data use rules in full where they forbid something**: ROSE, the sets behind the notice, test parts of label sets, what may not enter the repository; the notice of the three presets), the style, and for everything else the section of `docs/model.md` or `docs/validation.md` that has it.
Before a sentence goes, look whether `docs/` has its content; what stands nowhere else and is a rule or a measured fact that a change needs goes into the fitting section of the docs through hand 2 (write it into `HOME/work/for_the_documents.md` with the section where it belongs, not into the docs yourself). Keep a list `HOME/work/what_went.md`: every heading of the old file and where its content stands now.
Tests read `CLAUDE.md` (`tests/test_documents.py`, `tests/test_packaging.py`, `tests/test_octa_presets_noncommercial.py`, perhaps others: search): what they hold of it stays true, and a test that held a sentence which moved to `docs/` holds it there.

## Rules for all three

- Python is `/opt/vev/bin/python -B` with `PYTHONPATH=WT/src` (never the bare word python3, never pip); black and isort are `/opt/vev/bin/black`, `/opt/vev/bin/isort` (94). Tests: `cd WT && PYTHONPATH=WT/src nice -n 10 /opt/vev/bin/python -B -m pytest -q -x -p no:cacheprovider --basetemp=/dev/shm/join_<your number>/tmp tests/...`, file by file. Four cores shared; a process may take 2 GB; one build at a time. Set none of the variables
  MKL_NUM_THREADS, NPY_DISABLE_CPU_FEATURES, OMP_NUM_THREADS, OPENBLAS_CORETYPE, OPENBLAS_NUM_THREADS.
- Read only WT, HOME, the folders of the reports named above and `/opt/vev`. Do not open any other folder of the scratchpad, nor `~/.cache/vivarium_eye_vessels` yourself. No `du`, `find` or search over the scratchpad as a whole. No download. No git command that writes; `git diff`, `git log`, `git show` and `git status` in WT are fine.
- Eyes that may be grown: the seeds 6001, 11, 12 and 2001 to 2008. No seed from 9000 to 9023 and none of another reserved range is ever grown, read or written on a command line.
- Do not touch the governance files (`CODEOWNERS`, `.github/`, `LICENSE`, `update_readme.py`, `environment.sh`, `artifact_requirements.txt`, `.zenodo.json`), nor `presets_noncommercial*`. No number of the three presets that carry a notice is written into any other file.
- No composite score, no sum of rows, no count of rows that are met. No picture and no number of ROSE beyond what stands there now.
- Files are read and written with the file tools where one fits; no program on a command line longer than a few lines: put it into a file in `HOME/work`.
- The machine of this session can stop and start again without notice; if a call fails for that reason, make the same call once more. If a built-in safeguard stops or refuses something, do not try another way round it; say what was refused. Times come from the clock (`date -u`).
- Report: `HOME/REPORT_<1, 2 or 3>.md`, written as you go: what was done, what was run with counts, what is not done or not sure. If yours is there already, a hand before you was stopped: read it and go on from there.
