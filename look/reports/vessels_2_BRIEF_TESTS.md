# Side trees, second hand-over: the tests

The code of the side trees (`retina/side_trees.py`), of the bed in lines (`retina/lines.py`) and of what stands around them is final in the worktree `WT` = `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/pkg` (nothing is committed; the change is `git diff` and
`git status` there). `HOME` = `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/vessels_2`. Read whole, in this order: `HOME/BRIEF_CODE.md` (the order for the code; its section "Rules" holds for you too), `HOME/REPORT_CODE.md` (what the hand that wrote it did, and
**what a test has to hold** of every new rule), and of the first hand-over, `FIRST` = `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/capillary_look/package_v2/vessels`: the section "Tests" of `BRIEF.md`, `REPORT.md`, `work/around/NOTES.md`.

Test files for the first hand-over were written by two hands who were stopped by a restart of the machine shortly before their reports. They stand in `WT/tests` and passed on the code of then. Since then rules came and went and every number changed. **This piece of work makes the tests hold the code as it is now.**

Two hands work at the same time in the same worktree:

- **Hand A**: `tests/test_retina_side_trees.py`, `tests/test_retina_lines.py`. Tools of the hand before: `FIRST/work/take_out.py`, `cases_side_trees.py`, `taken_out_side_trees.txt` (143 rules taken out one by one, two of them not seen by any test: look at those two).
- **Hand B**: everything around: `tests/test_retina_capillaries_side_trees.py`, the drawn vessels under side trees (`tests/test_retina_drawn_table.py`), `test_retina_fields.py`, `test_retina_layers.py`, `test_retina_places.py`, `test_retina_wiring.py`, `test_retina_bed_params.py`, `test_retina_tissue.py`,
  `test_retina_bed_modules.py`, `test_vasculature_component.py`, `test_octa_dataset.py`, `tests/conftest.py`, `test_vnv_*.py` where one reads a field with side trees. Notes and outcomes of the hand before: `FIRST/work/around/kept/` (its lists of changes to the code that a test has to see: `list_*.py`, `mutate.py`).

What each does:

1. Run your files as they stand and sort what fails: a number that moved (pins: measure them again; tolerances in another numerical environment are three times what `last_digits.py` of the hand before gives: run it again on the new code), a rule that went (its tests go), a fault of the code (mend it as little as possible, run `HOME/work/compare.py`
   again so that the three networks of the trial stay equal, and say so in the report; hand A mends `side_trees.py` and `lines.py` alone, hand B everything else and reports a fault there).
2. Write the tests of the new rules, each on a case small enough to be read, as `REPORT_CODE.md` lists them. A test must fail when its rule is taken out: try that for every new rule in a copy of the package (under `/dev/shm/vessels_2_<a or b>`, removed afterwards), never in the worktree.
3. A test file runs alone as it runs with the others (Vivarium sets numpy to raise; the fixture `numpy_raises`). No test takes more than a minute or 600 MB in its own process unless it must; what several tests need is built once. A field with side trees costs 30 to 60 s: build as few as you can.
4. Doubled or empty tests go: a test that holds nothing that another does not hold is not worth its seconds. Say in the report how many tests each file has, its seconds and its megabytes.
5. black (94) and isort at the end. Type hints on every function.

Not yours: the counts of tests in the documents and in `CLAUDE.md` (`tests/test_documents.py` fails on them until another hand has written the documents: name the tests that wait for that).

Report: `HOME/REPORT_TESTS_A.md` or `HOME/REPORT_TESTS_B.md`, written as you go: what the files hold, what was taken out and seen, what was mended in the code, times and memory, what no test holds. If your report is there already, a hand before you was stopped: read it and go on from there.
The disk has about 300 MB left in all: temporary files go to `/dev/shm`, and pytest gets `--basetemp=/dev/shm/vessels_2_<a or b>/tmp`.
