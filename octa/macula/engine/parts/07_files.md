## 7. Files

All under `engine/`.

| what | where |
|---|---|
| this answer; the running log | `engine_answer.md`; `log.md` |
| the copy of the package source (one file changed: `retina/plexus.py`) | `src/vivarium_eye_vessels/` |
| the patch against the pinned source (`wt/engine_pin/src`); applied to the pinned `plexus.py` it gives the copy's (checked with `patch` and `cmp`) | `variants/engine_study.patch` |
| the variants as parameter files; as model specifications for `simulate run` and `vnv_report` | `variants/NAME.json`; `variants/specs/NAME.yaml` |
| one process of the study (the copy first on the path, one thread, `nice -n 15`) | `py.sh` |
| grow and measure a variant on eyes 6001 to 6008; the measures; the tables | `code/scan.py`; `code/macstats.py`; `code/tab.py` (`tables/all_rows_*.md`), `code/answer_tables.py` (`tables/table_2_*.md`) |
| the defaults give the pinned engine's eyes | `code/same_as_pinned.py` |
| the two pinned eyes under a variant | `code/pins.py`, `work/pins.json` |
| two reports side by side; two sets of drawings pixel by pixel | `code/report_diff.py`, `tables/report_diff__NAME.md`; `code/render_diff.py`, `work/render_diff__NAME.json` |
| do the vessels of a photograph keep course and lumen: from the trees (exact, two eyes); from node tables (eight eyes, a lower bound) | `code/kept_courses_state.py`, `work/kept_state__NAME.json`; `code/kept_courses.py`, `work/kept_courses__NAME.md` |
| the OCTA step (bed generator on the trees of a variant, the harness's quick table) | `code/octa_step.sh`, `code/keep_eye.py`, `code/build_field.py`, `code/octa_table.py`; `work/harness_out/`, `tables/octa_two_eyes.md` |
| drawings of node tables near the macula | `code/draw.py`, `sheets/` |
| seconds of the stage | `code/time_stage.py`, `work/time_stage.log` |
| the reports of the package's command (summary, scorecards per eye, drawings, node tables) | `work/reports/base`, `.../ref40_f15_tm1_nt`, `.../ref40_f15_tm1_nt_hold`, `.../tthinneg`, `.../tthinneg_f15` |
| per variant: the numbers of every eye and their means; the node tables of the eyes | `work/scan/NAME.json`; `work/nodes/NAME/` (kept for `base`, `ref40_f15_tm1_nt`, `ref40_f15_tm1_nt_hold`, `tthinneg`, `tthinneg_f15`; those of the other variants were deleted after measuring and are grown again by `code/scan.py`) |
| growth states of the eyes 6001 and 6002 | `work/eyes/base`, `work/eyes/ref40_f15_tm1_nt_hold` (those of `ref40_f15_tm1_nt` and `tthinneg_f15` and the eight networks of the OCTA step, 9 MB each, were deleted after measuring: `code/keep_eye.py` and `code/octa_step.sh` make them again) |
| the study's copy of the bed generator (the snapshot, unchanged) | `bed_proto/` |
| `code/patch_engine.py` | the first form of the code changes, superseded by the patch; kept as the record of what was applied first |

To repeat a row: `./py.sh code/scan.py variants/NAME.json` (eight eyes, 1.5 to 3 minutes; with the node tables
kept it only measures), then `./py.sh code/tab.py base NAME`. To repeat a report:
`./py.sh code/mkspec.py NAME; ./py.sh -m vivarium_eye_vessels.vnv.report variants/specs/NAME.yaml --output-dir
work/reports/NAME; ./py.sh code/report_diff.py work/reports/base work/reports/NAME`. To repeat the OCTA step:
`code/octa_step.sh "6001 6002" base NAME`.
