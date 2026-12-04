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
