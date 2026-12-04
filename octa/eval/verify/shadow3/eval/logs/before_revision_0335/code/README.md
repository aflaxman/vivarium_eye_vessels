# Harness: does training on simulated OCTA images help on real, hand-labelled OCTA?

All commands are run from anywhere with the interpreter of this folder's environment and with `-I`,
because the data folders are untrusted input (nothing is imported from them; the scripts add their own
folder to the import path):

    PY=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python
    CODE=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/code
    export OMP_NUM_THREADS=2

| file | what it does |
|---|---|
| `evaluate_simulated.py` | THE command: one folder of simulated images in, scores on the real test sets out |
| `simset.py` | the folder layout of a simulated training set, its checker and reader |
| `datasets.py` | loaders and fixed splits of the real sets; writes `../splits.json` |
| `metrics.py` | Dice, clDice, centre-line detection with tolerance, pixel fractions, ROSE-code Dice |
| `models.py` | the two networks (`frnet`: full resolution, 111,745 parameters; `unet`: 118,305) |
| `train.py` | training with augmentation, prediction, choice of the threshold, scoring, run records |
| `filters.py` | adaptive threshold and multi-scale vesselness, parameters from training images |
| `experiments.py` | the four kinds of run and their sizes |
| `run_all.py` | the baselines that need no simulator of ours, in order of importance |
| `report.py` | `../results.json` and `../results.md` from the run records |
| `prepare_kreitner.py` | puts the earlier simulator's public set into the layout (`../simsets/kreitner2024`) |
| `selftest.py` | checks of scores, loaders and layout on cases with known answers (no training) |
| `giarratano_shared_lines.py` | the Giarratano rater against themselves on shared border lines |
| `sheet_predictions.py` | pictures of predictions (ROSE ones only under `restricted/_sheets/eval/`) |
| `fill_protocol.py`, `protocol_template.md`, `protocol_parts/`, `timing_table.py` | write `../protocol.md` with the numbers of the records |
| `check_protocol.py` | tests that `../results.json`, `../results.md` and `../protocol.md` say what the records say, the numbers typed by hand included |
| `extra_dvc.py` | two extra runs on the deep complex of ROSE-1 (is its reference under-trained?) |
| `answer_rows.py` | the rows of `../results.json` as a flat list |
| `inspect_*.py`, `bench_*.py`, `pilot*.py`, `sheet_first_look.py` | the look at the files and the timing runs behind `../protocol.md` |

    $PY -I $CODE/selftest.py
    $PY -I $CODE/evaluate_simulated.py --set SET_FOLDER --tag NAME --check-only     # layout only
    $PY -I $CODE/evaluate_simulated.py --set SET_FOLDER --tag NAME --nets unet      # no real label
    $PY -I $CODE/evaluate_simulated.py --set SET_FOLDER --tag NAME --nets unet --few-labels   # and k real labels
    $PY -I $CODE/report.py && $PY -I $CODE/fill_protocol.py                         # tables and protocol again
    $PY -I $CODE/check_protocol.py --data                                           # do they agree with the records?

The layout of `SET_FOLDER` is described at the top of `simset.py` and in `../protocol.md`, section 6.
Without `--nets unet` the command trains the full-resolution network as well, which costs three times
as much per step. Under a busy machine set `OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1`: one thread was up
to four times faster than two when other jobs held the cores (`../protocol.md`, section 8).

After a change to a template, a part or a record: `report.py`, then `fill_protocol.py`, then
`check_protocol.py`. The work of 2 to 3 December 2026 was done in two sessions (the machine restarted);
the second kept a log, `../worklog.md`.
