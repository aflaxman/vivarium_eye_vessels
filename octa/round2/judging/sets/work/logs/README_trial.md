# Round 2 training sets for the main test: WORK IN PROGRESS (this file is replaced when the sets are finished)

State at 14:03 UTC, 3 December 2026. Read `log.md` for everything that was done and found.

- The queue (`code/run_queue.py`) is rendering eyes 6301 to 6324 for the four designs, both forms. It is
  resumable: start it again with `/opt/vev/bin/python -I -B code/run_queue.py` (one process; it skips what has
  its record under `work/records/`). A set folder is complete when it holds 96 pictures; until
  `code/finish_sets.py` has run, the folders have no `meta.json` and the harness refuses them.
- After the queue: `code/large2_measure.py sim units loss`, `... sprouts loss`, `code/large2_rule.py calibrate`,
  `sets`, `try-sim`; `code/measure_labels.py sets`; `code/finish_sets.py`; `code/check_sets.sh`;
  `code/registration.py`; `code/integrity.py`; `code/measure_pictures.py real` and `sets`; `code/sheets.py`.
- The two numbers of the second large-vessel rule are set (OCTA-500 training part only): `work/large2/rule.json`.
