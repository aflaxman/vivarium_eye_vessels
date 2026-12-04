## 13. Files

All under `/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round3/dead/judge/`.

- `findings.md` (this file); `log.md` (both judges, by the clock).
- `work/`: the tables made from the records: `sj_fault.md` and `fault_tables.md` (the fault by field and eye),
  `tables.md` (every field), `c_tables.md` (rule tests, tries to break it, spot checks), `order_tables.md` (the two
  orders), `gaps_tables.md`, `holes_tables.md`, `mnet_tables.md` (rows of the pattern), `text_table.md` (the text
  against the code, 32 rows), `sj_digest.txt` (the second judge's digest), `sj_left.md` (the branches by the rule's own measure and the rule asked
  again, build by build), and the same numbers as JSON.
- `rec/`: one record per build, per measurement and per comparison (`build`, `rows`, `diff`, `flow`, `flowstat`,
  `same`, `cols`, `gaps`, `holes`, `mnet`, `sj`, `left`, `render`, `test31.json`).
- `code/`: the first judge's tools (`own.py`, `text_rule.py`, `jd_*.py`, `q*.sh`) and the second judge's (`sj_*.py`,
  `sj1.sh` to `sj7.sh`); `code_b/`: the second judge of round 3's measuring code, unchanged.
- `pictures/gaps/` (first judge: the largest gaps of eight eyes, three states, superficial bed and all beds) and
  `pictures/sj/` (second judge: the ties, the joins, the wide part of eye 6803): drawings of simulated networks only.
- `proto_0/`, `proto_m/`: the copies that were run. `cache/`: the grown eyes 6921 to 6936 (11 MB each) and links to
  the earlier judges' eyes.
- No network is delivered by a judge; every one can be built again by `code/jd_build.py` with the arguments that its
  record names. The folder holds «FOLDER_MB».
