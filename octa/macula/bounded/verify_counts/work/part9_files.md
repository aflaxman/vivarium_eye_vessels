## 9. Files

All under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/verify_counts/`.

| file | what |
|---|---|
| `verify_counts.md` | this report (assembled by `code/vassemble.py` from `report_src.md` and the tables) |
| `log.md` | the running log, with the times and the mistakes |
| `eng/pin/src`, `eng/study/src`, `eng/bounded/src` | the three copies of the package source that were run: commit c632059 from the repository's objects, the study's copy, the colleague's copy |
| `code/vgrow.py` | one whole run of one eye under one variant in a fresh process; digest of every leaf; the variants and the probes |
| `code/vmeasure.py` | every measure of this report and my checker of the invariants |
| `code/vtables.py`, `code/vtotals.py` | the tables per eye, the comparison with the colleague's results, the pooled counts |
| `code/videntity.py`, `code/vtheirdigest.py` | leaf by leaf: off is the same eye; two processes; my runs against the colleague's kept digests |
| `code/vsweeps.py`, `code/vprobe.py`, `code/vterritories.py` | the bound after every sweep; the probes of other settings and of the stopping round; the territories |
| `code/vinspect.py`, `code/vwidest.py`, `code/vbits.py` | single rows that move or change lumen under the strict bound, and whether the last bit of a flow does it |
| `code/vsummary_theirs.py` | the colleague's summary recomputed from the colleague's own per-eye results |
| `code/queue.sh`, `code/gated.sh`, `code/run_*.sh` | one process at a time |
| `tables/fresh_all.md`, `tables/judge10_all.md`, `tables/all16.md` | every table per eye (64 each): six fresh eyes, ten judging eyes, all sixteen |
| `tables/totals.md` (and `totals_fresh.md`, `totals_judge10.md`, `totals_all16.md`) | pooled counts |
| `tables/mine_against_theirs.md`, `work/compare.json` | my numbers against the colleague's on the ten judging eyes |
| `tables/identity.md`, `tables/two_processes.md`, `tables/mine_against_their_digests.md` | the identities |
| `tables/probes.md`, `tables/probes_short.md`, `tables/rounds.md`, `tables/territories.md` | probes, stopping round, territories |
| `tables/their_summary_recomputed.txt` | the colleague's summary from the colleague's per-eye results |
| `work/measure/SEED.json` | every number of every eye and variant (sixteen files) |
| `work/sweeps.jsonl`, `work/bits.jsonl`, `work/probes.json`, `work/territories.json` | results of the probes |
| `work/their_selftest_now.log`, `work/their_measure_6001.log`, `work/theirs_code/`, `work/theirs/` | the copies of the colleague's self-test, `grow.py` and `measure.py` that I ran, and what they printed |
| `work/logs/q1.log`, `q2.log`, `q3.log` | every job of the three queues with its times |
| `work/ident/*.json`, `work/second/*.json`, `work/eyes/*.json`, `work/probe/*.json` | the record and the digest of every run (the arrays of the eyes, 2 MB each, are deleted; `code/vgrow.py ENGINE SEED VARIANT DIR` makes any of them again in ten seconds) |
