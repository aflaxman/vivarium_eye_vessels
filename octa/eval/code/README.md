# Harness: does training on simulated OCTA images help on real, hand-labelled OCTA?

All commands are run from anywhere with the interpreter of this folder's environment and with `-I`,
because the data folders are untrusted input (nothing is imported from them; the scripts add their own
folder to the import path):

    PY=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/venv/bin/python
    CODE=/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/eval/code
    export OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1     # one thread: up to four times faster than two when other jobs hold the cores

| file | what it does |
|---|---|
| `evaluate_simulated.py` | THE command: one folder of simulated images in, scores on real images out; `--dev` for the development mode |
| `simset.py` | the folder layout of a simulated training set, its checker and reader |
| `datasets.py` | loaders and fixed splits of the real sets; writes `../splits.json` |
| `metrics.py` | Dice, clDice, centre-line detection with tolerance, pixel fractions, ROSE-code Dice |
| `models.py` | the two networks (`frnet`: full resolution, 111,745 parameters; `unet`: 118,305) |
| `train.py` | training with augmentation, prediction, choice of the threshold, scoring, run records |
| `filters.py` | adaptive threshold and multi-scale vesselness, parameters from a joint search on training images |
| `experiments.py` | the kinds of run and their sizes; scoring on the test part or on the development part |
| `run_all.py` | the baselines that need no simulator of ours, in order of importance: filters, all labels, earlier simulator, null set, the bar of the development mode |
| `make_null_set.py` | writes the NULL SET (`../simsets/null_curves`): random bright curves on noise, no anatomy; the floor of every table |
| `report.py` | `../results.json` and `../results.md` from the run records in `../runs/` (test parts); `--pair A B` for two sets on the same few-label draws; also calls `report_dev.py` |
| `report_dev.py` | `../results_dev.json` and `../results_dev.md` from the records in `../runs_dev/` (development parts); written again by every `--dev` call and by `report.py` |
| `prepare_kreitner.py` | puts the earlier simulator's public set into the layout (`../simsets/kreitner2024`) |
| `selftest.py` | checks of scores, loaders, filter search and layout on cases with known answers (no training) |
| `giarratano_shared_lines.py` | the Giarratano rater against themselves on shared border lines |
| `sheet_predictions.py` | pictures of predictions (ROSE ones only under `restricted/_sheets/eval/`) |
| `fill_protocol.py`, `protocol_template.md`, `protocol_parts/`, `timing_table.py` | write `../protocol.md` with the numbers of the records |
| `check_protocol.py` | tests that `../results.json`, `../results.md`, `../results_dev.*` and `../protocol.md` say what the records say, the numbers typed by hand included |
| `extra_dvc.py` | two extra runs on the deep complex of ROSE-1 (is its reference under-trained?) |
| `answer_rows.py` | the rows of `../results.json` as a flat list |
| `inspect_*.py`, `bench_*.py`, `pilot*.py`, `sheet_first_look.py` | the look at the files and the timing runs behind `../protocol.md` |

## A simulated set, step by step

    $PY -I $CODE/selftest.py
    $PY -I $CODE/evaluate_simulated.py --set SET_FOLDER --tag NAME --check-only            # layout only, nothing is trained

While the simulator is being developed (any number of sets, as often as needed): the DEVELOPMENT MODE.
It scores on the real training and validation parts, never on a test part, writes `../runs_dev/dev__*.json`
and rebuilds `../results_dev.md` with the bar (best filter, null set, earlier simulator) beside the set:

    $PY -I $CODE/evaluate_simulated.py --set SET_FOLDER --tag NAME --nets unet --dev --seeds 0,1,2

For the final comparison of a few chosen sets: the TEST MODE (the saved networks are scored, not trained again):

    $PY -I $CODE/evaluate_simulated.py --set SET_FOLDER --tag NAME --nets unet --seeds 0,1,2    # no real label, test parts
    $PY -I $CODE/evaluate_simulated.py --set SET_FOLDER --tag NAME --nets unet --few-labels     # and k real labels (seed 0)
    $PY -I $CODE/report.py --pair NAME OTHER       # tables again; two sets against each other on the same few-label draws
    $PY -I $CODE/fill_protocol.py                  # protocol again
    $PY -I $CODE/check_protocol.py --data          # do tables and protocol agree with the records?

Rules that the numbers depend on:

- The layout of `SET_FOLDER` is described at the top of `simset.py` and in `../protocol.md`, section 6.
  Label rules of a set are to be set from the TRAINING parts of the real sets only (`datasets.load(name, "train")`).
- Every set is trained for the same number of steps (2,000); every row of every table states its steps.
  Compare sets with two or three seeds each; a difference under about a point of Dice is nothing
  (another seed moved the earlier simulator's rows by 0.002 to 0.005 and the null set's by up to 0.02;
  three times the steps moved a row by about a point).
- A run whose record exists is not repeated, so a set that has changed needs a new `--tag`. A tag names one set:
  the command refuses, before anything is trained, a tag whose records were made from another set (another folder,
  or the same folder with other images or labels). Records carry a fingerprint of what they were made from
  (`sim_fingerprint`); for the records made before 3 December 2026, 06:00, the folder and the name of the set are compared.
- A superficial set also satisfies the label policy of ROSE-1 deep; pass `--tests` to choose
  (`--tests giarratano,rose1_svc,octa500_3m` for a superficial set, `--tests rose1_dvc` for a deep one).
- Without `--nets unet` the command trains the full-resolution network as well, which costs three times
  as much per step.
- `--few-labels` belongs to the test mode and continues the network of seed 0.
- Adding seeds to a set that `../protocol.md` quotes (the earlier simulator, the null set) in TEST mode turns
  its row into a mean over seeds, and the numbers of the protocol follow it at the next `fill_protocol.py` (its
  section 4 then names the rows with several seeds; the sentences on the network that the few-label runs continue
  keep the row of seed 0). `check_protocol.py` fails only where a statement of the text no longer holds, so read
  sections 5, 9.2 and 9.3 again after such a run.

## The baselines again

    $PY -I $CODE/run_all.py --only filters                      # the eight filter rows (joint search)
    $PY -I $CODE/make_null_set.py [--check | --calibrate]       # the null set; --check: is the set on disk what the script makes?
    $PY -I $CODE/run_all.py --only sim_null,few_null,dev_bar    # null set rows; the bar of the development mode (no training where weights are saved)
    $PY -I $CODE/run_all.py --only dev_seeds                    # optional: seeds 1 and 2 of the bar's U-Nets, development parts only
    $PY -I $CODE/report.py && $PY -I $CODE/fill_protocol.py && $PY -I $CODE/check_protocol.py --data

After a change to a template, a part or a record: `report.py` (which writes the development tables as
well), `fill_protocol.py`, then `check_protocol.py`. The work of 2 to 3 December 2026 was done in three sessions (the machine restarted
once; the third session made the changes that an independent check, `../check/`, called for); the second and
third kept a log, `../worklog.md`. Records of superseded runs are kept in `../runs_superseded/` (the filter
rows of the search in two steps: `filter_search_two_step/`). The third session's changes were verified in turn
(`../verify/`, log `../verify/worklog.md`, corrections `../verify/out/corrections.diff`): that session added the
refusal of a tag whose records were made from another set.
