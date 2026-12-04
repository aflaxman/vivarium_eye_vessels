## Files

Everything of this task is under `octa/round2/judging/transfer/`; the harness wrote its own records
(`eval/runs_dev/dev__sim__r2_*.json`), weights of networks that saw simulated pictures only (`eval/weights/r2_*.pt`)
and tables (`eval/results_dev.md`, `.json`). No ROSE image is in this folder or on any sheet: ROSE-1 enters as
scores, marked fractions and histograms of network outputs without positions, and nothing was put under
`restricted/_sheets/round2_judging/`.

| file | what it is |
|---|---|
| `results.md`, `results.json` | this report; `results.json` holds every number of it, and under `structured` the summary that the coordinator's script reads |
| `log.md` | the trail: every hypothesis, what was run, what came out, with clock times (two hands: the takeover is at 18:45) |
| `code/run_queue.py` | the queue: 54 trainings, one at a time, resumable; `logs/queue.log`, `logs/queue_jobs.jsonl`, one log per training |
| `code/rescore.py`, `code/tlib.py` | every network read again from its weights (after the verifier's scripts of the pilot); `out/rescore/` |
| `code/report.py`, `code/prose/` | tables and text of this report; the sentences are in `code/prose/` with placeholders filled from `results.json` |
| `code/wrong.py`, `code/wrong_final.sh`, `code/run_alone.sh` | what the networks get wrong; `out/wrong.json` (best, worst and twin inner set), `out/wrong_slab.json` (the first colleague's trial, cited in Q1); sheets `sheets/wrong_*.png`, `sheets/slab_*.png` (OCTA-500 images only) |
| `code/check_records.py`, `code/check_untouched.py`, `code/finish.sh` | every record against its set; sets and harness against their state before the first run (`out/state_before/`); the closing steps (`logs/finish.log`) |
| `code/deliver.py` | the summary for the coordinator's script, from `results.json` (`out/structured.json`) |
