## 2. The variants

Parameter files: `variants/NAME.json` (the trials of section 1.5: `variants/trials/`). All with the default
parameters of the engine but for these; none sets a parameter that acts while the eye develops.

| | file | parameters | what |
|---|---|---|---|
| U | `U.json` | none | the unchanged engine |
| S | `S.json` | `fine_gain` 1.5, `refine_rounds` 40, `refine_template` -1, `refine_touch` 0, `refine_hold` 1 | the studied best variant as it is (the study's `ref40_f15_tm1_nt_hold.json`, the same five numbers) |
| S0 | `S0.json` | as S with `refine_template` 0 | the studied stage, not bounded, thin channels without a direction; never run before |
| B- | `Bm.json` | as S with `refine_bound` 2 | the bounded rule, thin template turned |
| B0 | `B0.json` | as S0 with `refine_bound` 2 | the bounded rule, thin channels without a direction |
| B* | `Bs.json` | as S with `refine_bound` 2 and `refine_slack` 0.3 | the bound with a slack of 30 % of the flow of every held channel; my one further variant, fixed on the development eyes before a judging eye was grown |

## 3. What was shown before any number was read

**My copy at its defaults is the pinned engine** (`work/identity_final.txt`; `code/digest_eye.py` grows one eye in
a fresh process and hashes every leaf of the growth state, the generator among them, and of the node table;
the digest is the check's). Eyes 6001, 6002 and 11 (the default eye that the tests pin), pinned source
(`wt/engine_pin/src`, 124 parameters) against the final file of my copy (139 parameters): every array and
every number of the pinned state is equal in mine (542, 563 and 524 leaves; the only three that differ are the
lists of keys of the state, of the mesh and of the parameters, which are longer in the copy), and all 49
leaves of the node table. The path taken when `refine_bound` is 0 is the study's code: `_remodel` gets a
label array of None and skips one `if`, `_finish` calls the stage where the study's patch calls it.

**The tests of the pinned commit pass against my copy** (copies of its test files, equal to the files of the
pinned worktree; the bounded option is off in every one of them): `test_retina_engine.py` 31 passed;
`test_retina_network.py`, `test_vasculature_component.py` and `test_shipped_specifications.py` 153 passed
(`work/logs/tests_*.log`). These are the counts the check had for the study's patch. The other test files
were not run.

**The studied stage in my copy is the study's.** The study's copy as it was copied (`src_study`, checksum of
`plexus.py` e04694ee..., the one the check quotes) with its `ref40_f15_tm1_nt_hold.json` against my copy with
`S.json`: eyes 6001 and 6002 equal in every leaf of state and node table but the list of parameter names. And
its counts: on the eyes 6001 to 6008 my column S gives the study's numbers (section 4, `tables/dev_summary.txt`:
supplying vessels 23.38 -> 17.75, side branches 2.86 -> 5.02 per mm, rows across 0.8 / 1.0 / 1.2 mm 31.5 /
37.5 / 48.0 -> 20.6 / 23.9 / 28.5, of 15 um and more 11.6 / 21.0 / 25.4 -> 12.4 / 14.2 / 17.0, straight rows
14.9 -> 7.1, kept label length 4.13 -> 3.46 mm/mm2, crossings 20.8 -> 14.2) and the check's (nearest row of
40 um 1.52 -> 1.13 mm; thin rows within 30 degrees of the radius 0.48 -> 0.10).

**One development, several closings.** Every variant acts only in the closing of development, so an eye is
developed once and each variant closes a copy of the state as it stands when `_finish` is entered
(`code/grow.py`). That this is the eye of a whole run with the variant's parameters was not assumed: whole
runs in fresh processes with another hash seed give the same digests, leaf for leaf (section 5.1,
`work/two_processes.md`).

**My own measures** (`code/selftest.py`, 39 of 39): the tail, the held vessels, the moves of the node table
and the label count on tables written by hand whose answer is known; my tail and my call of the anatomy card
against the numbers the check wrote down for the eyes 6001 to 6008 unchanged and best
(`engine_verify/work/wide_near_fovea.json`, `card_14.json`: largest difference 0); my count of held vessels
against the study's table 3.2 (two eyes: 212 channels within 1.5 mm, 78.8 % still photograph-wide, 61 new;
491, 72.1 %, 49). Everything else is the check's or the study's code, copied with only its imports changed
(`code/chk_*.py`, `code/study_macstats.py`; the first line of each file says what was changed).
