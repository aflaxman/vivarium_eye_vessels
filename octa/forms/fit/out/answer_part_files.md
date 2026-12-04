## 11. Files

All under `octa/forms/fit/` unless they begin with `octa/`.

- `log.md`: the running log (question, run, numbers, reading; UTC).
- `fit_answer.md`: this text. `out/presets_fitted.json`: every fit with its intervals, and the notes beside them.
- `code/`: `fitlib.py` (forms, boxes, the cost statistics, the design), `run_design.py` (renderings at the design
  points and the planted truths), `surface.py` (surfaces, cost, minimum, bootstrap), `fit_device.py` (the joint
  fit of a device), `tables.py`, `make_check_forms.py`, `run_check.py`, `choose.py` (check parts), `kind_bias.py`
  (two kinds of layout, or two lumens, at the same numbers), `sens.py`, `beam_probe.py`, `floor.py`, `aroma_prep.py`,
  `real_stats.py`, `presets.py` with `presets_notes.json`, `sheet.py`, `diag_surface.py`, `show_choose.py`; tests
  `test_fit.py`, `test_surface.py`; `probe_time.py`, `probe_measure.py`; `run.sh`, `spool.sh` with `jobs.txt` and
  `spool.log` (the queue: one job at a time, nice 15, one thread), `queue1.sh` (the first queue, replaced).
- `out/`: `test_fit.json`, `test_surface.json`, `colleague_tests_run.log`, `colleague_tests_before/`;
  `design__SET__KIND.jsonl` (Giarratano, OCTAGON, AROMA); `real__octagon.jsonl`, `real__aroma.jsonl`;
  `fit__DEVICE__TAG.json` and `.log` (tags `real`, `real_l8`, `real_noedge`, `A`, `B`, `A_l8`, `B_l8`, `real_noedge_d14`,
  `real_l8_d14`, `real_noedge_d4`, `regions_A_cvB`, `regions_B_cvB`, `A_first`); `tables__DEVICE.md`;
  `check_forms__DEVICE.json` (the numbers behind every label); `check__SET__KIND*.jsonl`;
  `choose__SET__KIND__TARGET*.md` and `.json` (every statistic and every pair of forms on the check parts);
  `kind_bias__SET__*.md` and `.json`; `sensitivities.json`; `beam_probe__SET__KIND.md`, `.json`, `.jsonl`;
  `floor__SET__KIND.md` and `.json`; `width_curve_plex.json`; `answer_part_*.md` (the parts of this text as they
  were written).
- `sheets/check_forms.png`: Giarratano check regions 22 to 25 and parts of two OCTAGON check eyes beside the
  renderings of their layouts under the specification's preset and the three fitted forms. No ROSE-1 picture.
- Added beside the colleague's layouts with the colleague's rule, nothing of the colleague's changed:
  `octa/forms/out/layouts/giarratano/*__self_w.npz` (30; the tracer's layouts of the regions with lumens from ridge
  widths; made by the colleague's `width_lumens.py apply giarratano self`, which also wrote
  `octa/forms/out/width_lumens_giarratano__self.json`) and `octa/forms/out/layouts/aroma/*__self_w.npz` (12 scans).
  The colleague's `out/test_forms_quick.json` and `out/test_layouts.json` were written again by the test runs
  (same checks; the copies from before are in `out/colleague_tests_before/`).
- **Everything that read ROSE-1 wrote under `octa/restricted/forms/fit/` and nowhere else as rows per scan**:
  `design__rose1__self_w.jsonl` (statistics of renderings of 10 fit scans), `real__rose1.jsonl` (statistics of the 30
  real training scans), `check__rose1__self_w.jsonl` (renderings of the 10 check scans),
  `check__rose1__self_w__kind.jsonl`, `check__rose1__hand__kind.jsonl` (4 fit scans), `floor__rose1__self_w.jsonl`
  (6 fit scans), and the `.log` files of those runs (progress lines). They hold numbers per scan; no image and
  no per-pixel array was written anywhere. In `octa/forms/fit/` ROSE-1 appears as means over scans and fitted
  numbers only (`fit__angiovue_3mm__*.json`, `choose__rose1__*.md`, `kind_bias__rose1__*.md`, `floor__rose1__self_w.md`,
  `tables__angiovue_3mm.md`, this text, the log). The ROSE-1 test folder, Giarratano's regions 31 to 55 and OCTA-500
  were not opened.
