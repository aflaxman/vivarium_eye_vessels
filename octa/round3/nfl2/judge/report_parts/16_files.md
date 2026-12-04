## 16. Files

Everything is under `octa/round3/nfl2/judge/` (the folder of this judging; nothing was written elsewhere).

- `report.md` (this report, put together from `report_parts/` by `report_parts/assemble.py`), `report.json` (the same
  findings as data), `log.md` (every hypothesis, run and result with its time by the clock, my two mistakes among them).
- `code/`: the first judge's copy of judge B's code (101 of 106 files byte for byte; five wrappers changed), and mine:
  `jw_*.py` (counts and probes), `jc_*.py` (collectors), `q*.sh`, `qlib.sh`, `master.sh` (the queues).
- `build/`: byte copies of the prototypes built with: `nfl2` (the mended bed), `nfl1` (first rebuild), `before` (refined
  prototype), `step2a` (the builder's step), `probe_text` and `probe_text3` (the text's probes: three and one changed
  lines of `nfl.py`); `cache_shared` (the eighteen grown eyes, 188 MB).
- `nets/`: the build record and the description of every network built here (222 builds); no table of a network is left
  but the links to the fourteen delivered fields, whose bytes my builds have.
- `work/`: every measurement, one file per field and script (`w`, `saved_wiring`, `own`: the three counts of ways; `same`,
  `reach`, `other`, `revived`, `overlap`: the rules; `bed`, `ends`, `through`, `m`, `ladder`, `lane`, `slivers`: the rows;
  `head`, `ties`, `tips`, `headflow`: the nerve head; `flow`: the solve; `harness`; `expect`), the collectors' tables
  (`*_all.json`, `*.md`), the queue logs.
- `pictures/`: the scripts, 96 rendered pictures with their records (`renders/`), `measured_rendered.jsonl`,
  `jp_table.md`.
- `sheets/`: 19 sheets. Six hold real crops and are named `with_real_...` (for judges; not for the owner's folder); eight
  are rendered crops of the three beds (`simulated_...`); five are drawings of the graph (`graph_...`).

The folder holds 286 MB at the end (it never held more than 310 MB): 188 MB of grown eyes, 57 MB of records, 43 MB of
measurements, 18 MB of pictures and sheets.
