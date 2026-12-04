## 8. Files

All under `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/judging_instrument/engineering/`.

- `LOG.md`: the running log of experiments and hypotheses, in the order they happened, with the wrong turns.
- `physics/proto/`, `export/proto/`: the copies that were run (unchanged, but for response tables that the thin volume wrote into its own folder).
- `tools/`: `eng_lib.py` (networks, layer adapter, depth mapping, the response table without the Otsu step), `run_one.py` and `queue2.sh` (the run matrix), `determinism.py`, `registration.py`, `visible_check.py`, `label_measures.py`, `public_labels.py`, `policy_stats.py`, `av_check.py`, `wide_in_slab.py`, `disc_layers.py`, `later.py`, `misc_physics.py`, `edge_cases.py`, `profile_cost.py`, `randomise_run.py`, `spread_stats.py` with `test_spread_stats.py`, `real_spread.py`, `parameters.py`, `test_safe_response.py`, `audit_pictures.py`, and the scripts that make the tables.
- `out/`: `matrix/runs.jsonl` (one record per run: times, memory, load, checks, label summaries) with the pictures; `tables/`; `determinism/`; `registration_*.json`; `visible_*.json`; `policy/` (the six sets in the harness layout); `public_labels.json`; `wide_in_slab.json`; `disc_layers.json`; `later_*.json`; `misc_physics.json`; `edge_*.json`; `profile_*.json`; `randomise/`; `real_spread.json`; `spread_summary.json`; `parameters_*.json`; `audit_pictures.json`; `test_safe_response_triton_3mm.json`; `sheets/` (simulated pictures only).
