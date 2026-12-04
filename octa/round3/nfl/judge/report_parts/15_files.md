## 15. Files

Everything is under `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/nfl/judge/`; nothing was written outside `octa/round3/nfl/`, and nothing of `octa/round3/combined/`, of the judges' folders, of the specifications or of the repository was changed.

- `report.md`, `report.json` (the tables of this report as data), `log.md` (every step with the clock; the first judge's entries up to 00:58, mine from 01:03).
- `code/`: judge B's code, byte for byte (`work/md5_code_judgeB.txt`), and the scripts of this judging (`jm_*.py`, the queues `jq.sh`, `jmq.sh`, `jrun.sh`).
- `build/nfl/proto` (byte copy of the builder's `proto/`), `build/before/proto` (the refined prototype), `build/probe_*` (the probes; each differs from the builder's copy by the lines named in the log), `build/cache_shared` (the grown eyes).
- `work/`: every measurement as JSON: `m/` (judge B's rows), `rows.json`, `bed/`, `expect/`, `ends/`, `through/`, `w/` and `saved_wiring/` (wiring rows), `same/`, `same2/`, `reach/`, `reach_roles/`, `other/`, `head/`, `lane/`, `flow/`, `flow_compare.json`, `records_nfl.json`, `bytes_all.json`, `harness/`, `harness_two.md`.
- `pictures/`: the rendered scenes' measurements (`measured_rendered.jsonl`), `jm_pic_rows.md` (one acquisition), `jm_pic_two.md` (two). `sheets/look_*.png`: the four sheets (OCTAGON and AROMA scans beside rendered ones; no ROSE picture).
- `nets/`: the descriptions (`*.json`) and build records (`*.build.json`) of all 119 builds, with the md5 sums of their tables. The node tables, segment tables and layer files were deleted after measuring, as the rule of the round asks; any of them builds again with `code/jq.sh` and the lists `work/list_*.txt` (seconds each, the same bytes).
- **Disk.** The folder held 1.6 GB while measuring (1.4 GB of built networks). After the 357 table and layer files of the 119 builds were deleted it holds 191 MB: 149 MB of prototype copies and grown eyes (`build/`), 21 MB of measurements, 20 MB of descriptions and build records, 14 MB of picture measurements and rendered scenes, 8 MB of sheets.
