## 9. What was chosen after seeing the judging eyes

The rule, its numbers, the six variants and the limits of the tables (`code/tables.py`) stood before the
first judging eye was grown at 01:41 UTC (`plexus.py` of the copy: sha256 c416561a..., unchanged since; the
log has the order of things). After the judging eyes had been measured:

1. **One row was taken out of the table of invariants**: "the rows of sites carry the flow of the state".
   It failed in every eye under every variant, the unchanged one included, and turned out to be no invariant
   (section 5.1).
2. **One measure was added because of that**: `code/held_rows.py`, the lumen and place of the ROWS of the
   photographed channels (section 5.3). It is the measure by which the strict bound looks worst (3 rows in
   100 with another lumen), and it was made after I had seen that the channels themselves were kept. And
   one that could only confirm: the bounded variants were added to `code/territories.py` (the held channel
   of every thin site, variant against unchanged eye; section 5.3, last point).
3. **The eyes of the sheets** were chosen by the tails of the judging eyes, as the task asks (section 6).
4. **The eyes of the OCTA step** (6001 and 6002 because the study measured them, so that my chain could be
   held against its tables; 2001 because it is the check's eye; 101 as the first seed of the report) and
   the rows shown from the harness's table.
5. **Which rows of which tables the prose names**, and every reading in sections 5 to 8.
6. `code/measure.py` was changed once after the first measurements of the DEVELOPMENT eyes and before the
   judging eyes (a guard for a system without a photographed channel, which only the hand-made test has);
   not after.

Nothing was run a second time on the judging eyes with another rule or another number, and no trial
variant (`variants/trials/`) was run on them.

## 10. Not done, and what I pass on unchecked

**Not done.**

- No person and no panel looked at anything. Every judgement of a picture here is mine, an AI vision
  model's, of drawings of node tables; I looked at no OCTA picture and no fundus drawing of a variant.
- The slack on the judging eyes at any value but 0.3; the dial of section 1.5 is the development eyes only.
- `refine_bound` 1 (no cap) on the judging eyes; the bounded stage before the engine's closing step; a
  territory of a whole photographed vessel; a slack that lets a held channel lose more than it may gain; a
  bound that holds only the vessels above some larger flow; any number of the stage but the slack fitted
  (the reach, `fine_q`, the gain were tried at one or two other values under the strict bound only).
- The fundus drawings pixel by pixel (the check's `render_compare.py`), the thirty seeds of
  `docs/validation.md`, the two eyes that the tests pin under a variant, the coarse plexus; of the package's
  tests only four files of the pinned commit (184 tests, the bounded option off in all of them).
- OCTA scale beyond four eyes, one acquisition, one device (AngioVue 3 mm), form VL, the harness's quick
  mode: no flow row, no rule test, the first version of the bed generator (the snapshot the study used),
  the instrument at its start values. The harness says that in quick mode less than three SDs of an
  acquisition between two networks is nothing (1 to 3 lines per circle, 0.5 to 1.6 spokes, 0.010 to 0.023
  of the closed share): unverified by me.
- The patch as package code: study names ("ENGINE STUDY", "BOUNDED STAGE", `study_closing`), switches
  written 0 / 1 / 2, `black --check` fails on the file (as it does on the study's copy), no test of its own
  in the form of the package. `_limits` walks the held tree in Python (a few thousand sites; 0.9 s more per
  eye than the strict bound, mostly the take-backs).
- Another processor: everything ran on one machine. A node table is not the same on every processor
  (`CLAUDE.md`), so the digests hold here.
- The development branch has moved since the pin (the check found the study's patch still applies to
  6acab4b); I did not try mine on it.

**Passed on unchecked.** The real numbers beside the counts (14 to 18 supplying vessels, about 8 side
branches per mm, the vessels that stand out and the spokes of real pictures, the graders' crossings and kept
length, the tolerance of 10 to 28 crossings) are the study's, the harness's and the capillary
specification's as they give them (ROSE: Ma et al. 2021; the numbers only, no picture was opened). The
targets and tolerances of the anatomy card are the package's. The check's numbers for its eyes 7009, 7008
and 11 were not reproduced (not my eyes); for 6001 to 6008, 2001, 0 and 103 my numbers are its numbers
wherever both measured.

## 11. Files

All under
`/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/bounded/build/`.
Nothing outside this folder was written; the repository, its worktrees, the study and the check were only
read.

| what | where |
|---|---|
| this answer; its parts and the script that joins them with the tables; the running log | `bounded_answer.md`; `answer_template.md`, `answer_parts/`, `code/build_answer.py`; `log.md` |
| the rule: my copy of the package source (one file differs from the pinned source and from the study's copy: `retina/plexus.py`, sha256 c416561a...) | `src/` |
| the patch against the pinned source (18 hunks, 442 lines added, 22 removed: the study's patch and the rule) and against the study's patched copy (9 hunks, 220 added, 8 removed: the rule alone); each applied to its base gives my file (`patch`, `cmp`) | `variants/bounded_against_pinned.patch`, `variants/bounded_against_study.patch` |
| the study's copy as copied (for the comparison of S) | `src_study/` |
| the variants; the trials on the development eyes; the model specifications of the reports | `variants/U.json, S.json, S0.json, Bm.json, B0.json, Bs.json`; `variants/trials/`; `specs/` |
| one process with my copy, the pinned engine, the study's copy; one short command between two processes of a queue | `py.sh`, `pyp.sh`, `pys.sh`; `code/gated.sh` |
| grow an eye once and close it under several variants; one whole run with a digest; compare digests | `code/grow.py`; `code/digest_eye.py`; `code/compare.py`, `code/two_processes.py`, `code/vivarium_same.py` |
| measure (items a to h); my own measures tested; the check's and the study's code as copied | `code/measure.py`; `code/selftest.py`; `code/chk_macula.py`, `chk_strange.py`, `chk_voids.py`, `chk_invariants.py`, `study_macstats.py` |
| territories; rows of held channels; facts of the prose | `code/territories.py`, `work/territories.json`; `code/held_rows.py`, `work/held_rows.json`; `code/facts.py`, `work/facts.json` |
| tables; one line per variant | `code/tables.py`, `tables/dev_*.md`, `tables/judge_*.md` (`*_all.md` has all of a set); `code/summary.py`, `tables/dev_summary.txt`, `tables/judge_summary.txt`, `tables/dev_choices.txt` |
| per-eye results as JSON | `results_dev.json`, `results_judge.json` (every number of `code/measure.py`, per eye and variant), `results_report.json`, `results_octa.json`; per eye and variant also `work/measure/` (the trials of the development eyes among them) |
| the reports; their tables | `work/reports/NAME/` (summary, scorecards per eye; the node tables and drawings inside were deleted), `code/mkspec.py`, `code/report_tables.py`, `tables/report.md` |
| the OCTA step | `code/octa_eye.py`, `code/octa_field.py`, `code/octa_step.sh`, `code/octa_table.py`; `work/octa/out/` (the harness's own tables), `tables/octa.md` |
| the sheets | `code/draw.py`; `sheets/` (20 sheets), `sheets/looking/` (the same panels in two files per sheet) |
| identity and tests | `work/identity_final.txt`, `work/two_processes.md`, `work/vivarium_same.md`, `work/logs/selftest.log`, `work/logs/tests_*.log`, `work/tests_pin/`; digests `work/digests/` (of the pinned engine, of my copy at its defaults, of the study's copy, and of every eye and variant by copy-and-close; those of the second processes were deleted after the comparison) |
| the queues, as they ran | `code/queue1.sh` ... `code/queue9.sh`; `work/logs/` |

**Disk.** The folder held 633 MB at its largest (for some minutes above the 600 MB the task allows, until
the caches of the trial variants were deleted) and holds 73 MB now. Deleted after measuring: the node
tables, the trees and the kept states of development of the thirty eyes, the node tables and drawings inside
the five reports, the eyes and networks of the OCTA step, the digests of the second processes. Each is made
again by the script named above (about 40 s of processor time an eye for growing, closing and measuring).

To make an eye again: `./py.sh code/grow.py SEED U S S0 Bm B0 Bs` (grows the eye once, 6 to 8 s of processor
time, and closes it six times), then `./py.sh code/measure.py SEED U S S0 Bm B0 Bs`, then
`./py.sh code/tables.py judge U S S0 Bm B0 Bs`. A whole run of one variant in one process:
`./py.sh code/digest_eye.py SEED Bm`.
