# Log of the writer of instrument specification version 3

Folder: /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/design/instrument_v3
Task: write instrument_spec_v3.md (complete), changes.md, not_taken.md.

- 01:36 UTC (4 Dec): started. Folder was empty, no NOTE_FROM_THE_COORDINATOR_*.md, no LAST_CHECK_RESULT.md.
  Plan: read v2 in full, then the evidence in the order of the task (digest of item 1 first, checks before answers),
  then the built core and the journal; then write.
- 01:38 UTC: read v2 in full; the digest of item 1, raw_verify.md, raw_answer.md (table and limits); continuity verify_answer.md in full, model_answer.md sections 1 and 7; the renderer update: update_final.md and README_final.md are TEMPLATES with unfilled @TOKENS@ (22 and 20 of them): the filled texts are render/update.md and render/README.md (21:59), which I read instead (sections 1, 2.3, 2.5, 3, 4, 5.1, 7, 8, 9); forms/verify/verify_answer.md in full. Next: forms/fit/fit_answer.md section 8, content_answer.md, transfer verify + results, grader verify + rules + runs, capillary spec v3 section 1.3 and 9, the built core, the journal.
- 01:41 UTC: read the forms fit (sections 0, 7, 8, 9), content_answer (short, 7.2 to 8), transfer/verify.md in full, the sets README on large2 (4.1 to 4.5), grader/verify in full, rules_answer sections 1 to 4, tables.md head; capillary spec v3 sections 1.3, 3.4, 4 item 5, 9.0, questions; the branch CLAUDE.md on octa/ (digest of the built core); the journal: every departure, not_done, finding and surviving mutant of the 13 reports (dumped to work/journal_departures.txt). No coordinator note in my folder's parent so far.
- 01:47 UTC: reading done. Findings that shape the text (for a successor):
  * built code reads roles by NAME ("kept vessel of the node table", "capillary of a bed": scene.legacy_network,
    vnv/octa_measures phantoms, tests/octa_helpers.py); capillary spec v3 renames role 0 and renumbers (12 roles): the core
    amended must read kind and TREE_ROLES and find a role by (kind, bed) in the format's own tables.
  * legacy_network completes old layer files with (80, 9, 0.5); the merged base has elm_to_bm (77, 14, 1.0). Computed with
    the package (seed 11, temporal meridian; new defaults against the old as an override): z_rpe -0.5 um at the fovea,
    -1.15 at 0.5 mm, -0.5 at 1 mm, +0.69 at 2 mm, +0.75 at 3 mm; ZEISS_IPL -0.35, -0.8, -0.35, +0.48, +0.52 um; z_elm -2.0 at
    the fovea. Decision: the adapter keeps its numbers (pictures of the stand-ins unchanged); networks of the port bring
    their own layer file.
  * gains of the look laws computed here (deterministic; agree with the experiments' 1.960, 1.536, 1.125, 1.076):
    weibull c 0.60 P 1: 1.1253 (1.3 looks), 1.3987 (2.3), 1.9611 (8), 2.1293 (12); weibull c 0.35 P 3: 1.0764, 1.2338,
    1.5364, 1.6243; lognormal 0.45: 1.089, 1.2879, 1.7414, 1.8934. Rule for P 2 or 3 without a generator: product of
    cosine nodes (M 1024 / 128), checked against 4,000,000 draws to 0.0003.
  * update_final.md / README_final.md of the renderer are templates; the filled files are render/update.md, render/README.md.
  PLAN: write the text as parts under work/parts/ and assemble instrument_spec_v3.md from version 2 by work/assemble.py
  (kept line ranges of v2 by anchors, replacements with asserts, new parts). Then changes.md, not_taken.md, checks.
- 02:04 UTC: parts written so far under work/parts/: p00_head, p01_decisions, p11_modules, p12_asbuilt, p13_streams, p21_network, p22_surfaces, p23_legacy, p34_constants, p35_defocus, p37a_looks, p37b_since, p38_tail, p39a_slabs, p39b_floor, p311_maps, p312_record, p313_add, p314_add, p315_forms, p41_record, p43_fit. Still to write: p46 (evidence per preset, must-not-claim), section 5 note, section 6 parts, 7 edits, 8 parts, 9 parts, 10, 11, 12, then work/assemble.py, changes.md, not_taken.md, checks. Check parts for the joint fit named from octa/forms/out/splits.json and the design files (rendered: ROSE-1 train_01,04,...,28; OCTAGON 10 eyes; AROMA 6+6).
- [Left out of this copy: a passage written for the owner of the project.]
- 02:48 UTC: READ NOTE_FROM_THE_COORDINATOR_0245.md (the key is renamed on the branch: as_mo_2016_with_mo_lumens, commit 7315828; the tip of the branch is 7315828; package C still looks for other pronouns). Worked in. DONE: work/assemble.py builds instrument_spec_v3.md from version 2 (kept line ranges with asserts) and work/parts/*.md; run it again after any edit of a part (nice -n 15 /opt/vev/bin/python work/assemble.py). changes.md (62 rows and a table of corrected numbers) and not_taken.md (30 entries) are written by hand. Checks made: every table row has the cells of its header; no gendered pronoun in the three files; every cross-reference to a section, a risk, a question and a test exists; every number of the new parts was searched in the cited files (work/numcheck.py: what is found in none are the gains that this text computed, recomputed at 02:40, the size of the capillary specification and section numbers); the "does not stand" lists of the raw, continuity, forms, transfer and grader checks were read again against the text (one statement corrected in 4.6: fitted Weibull forms cost 9.3 to 17.7 on the check parts, not all above the preset's 10.9). The built code cites no section number of the specification (searched), and every section of version 2 keeps its number. Not done: a second full read of the 4,701 lines after assembly (the parts were each read when written; seams and tables were checked by script and by sampling).

# Log of the rework after the two reviews (another agent than the writer; scripts under rework/)

- 03:40 UTC (4 Dec): started. Task: work the findings of review_evidence/review.md (R1 to R18) and review_builder/review.md
  (A1, A2, B1 to B8, C1 to C25, D1 to D12) into instrument_spec_v3.md, changes.md, not_taken.md; write findings.md.
  The text as the reviewers read it is kept under before_reviews/ (spec sha256 9e0c556b...; changes.md, not_taken.md,
  log.md). Coordinator notes in the folder: 0220, 0245, LAST_CHECK_RESULT.md; none newer. I edit the assembled
  instrument_spec_v3.md directly: from here on work/parts/ and work/assemble.py are OLDER than the text and must not be
  run again (they would undo the rework).
- 03:55 UTC: read both reviews, the whole text (4,701 lines), changes.md, not_taken.md, the forms check and the raw check in
  full, the grader check (sections 2.4 to 7), the note of 19:05 with its additions, and the places of the fit, the
  renderer update, the transfer check and the capillary specification that findings hang on. CHECKED BY MYSELF (scripts
  and their output under rework/):
  * R1 / A2 (check parts): rework/rendered.py reads all 54 row files under octa/forms and octa/restricted/forms. Real
    pictures WITHOUT any rendering row: ROSE-1 train_11, 14, 17, 26, 29 (five); OCTAGON 30-39_2_R, 30-39_2_L, 40-49_1_L,
    40-49_2_L, 50-59_1_L, 50-59_2_R, 60-69_2_R, 60-69_2_L (eight); of AROMA's check list the 30 that were not rendered
    are in no row file. The two reviewers DISAGREE on ROSE-1 (five against seven): the builder's reviewer read octa/forms
    only; train_20 has eight rendered floor variants in restricted/forms/fit/floor__rose1__self_w.jsonl and train_23 four
    and two fitted forms in restricted/forms/fit/check__rose1__self_w__kind.jsonl and check__rose1__hand__kind.jsonl.
    The row files decide: five. A search of all of octa/ for the five scans and eight eyes finds, beside layouts and
    lists, only readings of real pictures (continuity, grader, the harness's trainings): no rendering of a layout.
  * R2: rework/part_means.py (means over parts only): grain of wide vessels 0.103 (all 30), 0.097 / 0.116 (forms fit /
    check list), 0.107 / 0.096 (parts of 4.3 as reviewed), 0.104 (SD 0.027, 25 scans) / 0.098 (SD 0.011, 5 scans) for the
    reworked parts: difference 0.006, SE 0.007.
  * B3: the reviewer's ta20.py run again on the built core: quotient 0.6965 (0.698, 0.695), outside T-A20's window.
  * A1, B7, C19: port_roles.py, amount0.py, standins.py run again: as the review says. B5: seglen.py: a segment of the
    node table is 39 um in the median in a 3 mm field (seed 11), a vessel between forks 7 segments and 261 um.
  * B1, B4, B6, B8, C1 to C25, D1 to D12, R3 to R18: each held against the file or the code it names (all hold; what I
    decide where a reviewer leaves a choice is in findings.md).
  * The few-label test: results.md written 03:48 UTC holds records of 132 of 196 jobs; unchecked, incomplete: no number of
    it is quoted.
  NEXT: the edits, section by section from the top; then changes.md, not_taken.md, findings.md; then the read-through.
- 04:02 UTC: no new coordinator note (0220, 0245 and LAST_CHECK_RESULT.md only). Edits done so far, top to bottom: head (reviewed; preprint), section 0 (D4, D5, D6, D18, D24), 1.1 (digest, rests_on_all_scans, NOT_CLAIMED, CALIBRATIONS, KNOWN_MISSES, scene_of; 11a), 1.3 point 4 (keys of every stream), 2.1 (roles as the built core has them; tree_segment not used to group; notes; count), 2.3 (five built test functions), 3.4, 3.5 (order of the draws; convention of a displacement; reach), 3.7 (tables kept; P; quotients against what the chain renders; the reference column; third thing that would decide), 3.8 (no cap), 3.9 (kept sentence), 3.12, 3.13, 3.15, 4.1 (six entries), 4.3 (check parts from rework/rendered.py; layouts; step 0; the procedure, replaced as a block from rework/block_43_procedure.md), 4.6, 4.7. NEXT: section 6 from its introduction on, then 7, 8, 9, 10, 11, 12.

- 04:19 UTC, 04 December 2026. No new note of the coordinator (0220 and 0245 only). Since the last entry the spec got: section 6
  (6.4 gain table and theta_S through compose.static_noise; 6.5 chains of drawn pieces, Policy comments,
  T-L14; 6.7 the record of a calibration; 6.8, 6.10), section 7 (wiring.eye_plan, a network per scene,
  scene_of, settings_without_a_step, --flow probed before run.json, times/ instead of time columns,
  KNOWN_MISSES), section 8 (11a/11b, grain by parts, 8.9 with 132 of 196 jobs and no result), 9.1 and
  the new 9.3 (rework/block_93_tests.md: sixteen new tests), 10.1 (d) and as_format, the table of 10.2
  (rework/block_102_table.md), package C, and now the package texts 6, 7, 8, 10, 11a, 9, 11b
  (rework/block_102_packages.md, applied with rework/replace_block.py), the fallbacks, the risks R5,
  R18, R19, R24, R25, R28, the questions 1, 4, 10, 12, and in section 12 Q16, Q21, Q25, Q26, the list
  of what does not fit (items 6 and 8), "What this text asks the capillary specification to say" and
  the first and third point of "What changes".
  NEXT: search for leftovers; changes.md; not_taken.md; findings.md; the read-through of the whole
  text; the count of lines; the answer.

- 04:34 UTC, 04 December 2026. No new note of the coordinator (0220 and 0245 only). Done since the last entry:
  - the leftovers searched and mended (rework/crossrefs.py: every test, risk, requirement, decision and
    question that the text names exists; no table row with another number of cells than its head; no
    gendered pronoun; the old wordings "ten scans", "fourteen eyes", "three conditions", "four tests" are
    gone but where the text tells what was found);
  - changes.md written anew: every row says what the text says now; both citations at its head; a table
    of the numbers of the first text that the rework corrects; the rows by finding; and, as its last
    part, the record of every finding of the two reviews with its verdict, what it was held against and
    what changed;
  - not_taken.md: citations at its head; entries 11, 17, 22 and 28 corrected; a new part, entries 31 to
    39, for what a review proposed and the text does not take.
  - THE FILE findings.md DOES NOT EXIST. The task asks for it. The tool with which this agent writes
    files refused it ("Subagents should return findings as text, not write report files"), and the
    agent did not go round the refusal with another tool. Its whole content is the last part of
    changes.md ("The two reviews of version 3: each finding, whether it held, and what changed"), and
    the head of the specification, its risk R28 and the heads of changes.md and not_taken.md point
    there. Whoever may write the file can cut that part out of changes.md as it stands.
  - the last reading: the mechanical checks over the whole text (above), the names and numbers that the
    rework brought held against every place that states them (tail weights, parts, grain, 0.697, the
    signatures of shifts, scene_of, settings_without_a_step), and a reading of the changed parts (head,
    section 0, 3.5, 3.8, 4.3, 6.5, 6.7, 6.9, 7.1 to 7.3, 8.6, 8.8, 10.2, 11, 12). It found and mended: in
    7.2 "run.json before any eye is grown" against the rule of --flow in 7.1; settings_without_a_step
    missing from the list of 1.1; a signature of read_again that could not make the report of 6.9; in
    Q16 a wrong length for a tree_segment. NOT done: a second reading of the 5,000 lines word by word;
    sections 3.1 to 3.4, 3.6, 3.9 to 3.14, 4.2, 4.4, 4.5, 5, 6.1 to 6.3, 8.2 to 8.5, 8.7 and 9.1 were
    read where a finding touched them and otherwise only by the scripts.
  - the specification has 5470 lines.
  - (04:35 UTC) For a successor: the block files of rework/ (block_43_procedure.md, block_93_tests.md,
    block_102_table.md, block_102_packages.md) were each applied once with replace_block.py and the
    text was edited after that (two signatures in package 9 among others): they are older than the
    text and must not be applied again. The text is instrument_spec_v3.md alone.
