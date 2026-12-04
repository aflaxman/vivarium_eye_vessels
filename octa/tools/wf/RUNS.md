# Workflow runs in flight, and how to bring each back after a restart

Written 3 December, 13:24 UTC, after the session restarted at about 13:17 and cut six runs.
The arguments of every launch are in `args/` (made by `dump_workflow_args.py` from the session transcript);
the scripts as they were before the resume notes were added are in `before_restart_1317/`.

| Experiment | Script | Run id | State at 13:24 | To resume |
|---|---|---|---|---|
| E14 capillary base | `/root/.claude/projects/.../workflows/scripts/capillaries-base-packages-wf_964a4cf6-8a1.js` | wf_964a4cf6-8a1 | NOT resumed yet (document stage cut; branch wip/capillaries-base at 200be4f, clean) | resumeFromRunId with args {scratch, resume_document: note} |
| E15 open beds | `.../workflows/scripts/why-real-beds-look-open-wf_52d287a1-17f.js` | wf_52d287a1-17f | model:mechanisms running again, then verify:answer | same args as the last call in args/ |
| E17 thin twigs | `.../workflows/scripts/thin-twigs-in-the-picture-wf_10eb32b2-d37.js` | wf_10eb32b2-d37 | two raters running, then twigs:verify (prompt extended 13:25) | args {scratch} |
| E18 instrument core | `octa/tools/wf/build-packages.js` | wf_d34bafe0-5de | integrate:a running again; then waves b, c, document, reviews, fix, check | same args as the last call in args/ (with resume_notes) |
| E19 pre-training test | `octa/tools/wf/judge-round2-part2.js` (only=transfer) | wf_8d7bb56d-4bb (first run wf_eaf306b1-992 was cut in sets:make) | sets:make running again | fresh launch with the notes of the last call plus a restart note, while no stage has finished; resumeFromRunId once one has |
| E20 round 3 | `octa/tools/wf/round3-combined.js` | wf_05f6b0f0-57b (first run wf_1ccde421-a21 was cut in build:combined) | build:combined running again | as E19 |

Rule for a resume: a finished stage stays cached only if its prompt is unchanged, so a note for the cut
stage is appended to that stage's prompt alone (an argument that only that prompt reads), never to the
shared context.

## Changes since 13:24

- 15:02: E17 (thin twigs) finished with its verification: results in octa/twigs/workflow_results.json and
  octa/twigs/verify/verify_answer.md. Nothing to resume.
- 15:05: the renderer update of the judging (E16 part 2) launched: script octa/tools/wf/judge-round2-part2b.js,
  args only=renderer (in args/), run id wf_c92d5541-2f3: tool:renderer-update -> tool:renderer-check. After a
  restart: fresh launch with the same args plus a restart note in notes while no stage has finished.
- A background script octa/tools/renice_compute.sh keeps the agents' compute jobs at nice 15; it ends with the
  session and has to be started again by hand (run_in_background).
- 15:14: round 3's build stage returned (result saved as octa/round3/build_combined_result.json); the run
  wf_05f6b0f0-57b went on to judge:combined-a. A resume now keeps the build from cache: resumeFromRunId
  wf_05f6b0f0-57b with the args of the launch of 13:21 (in args/).
- 15:43: E15's model stage returned; verify:answer runs. Resume: resumeFromRunId wf_52d287a1-17f with the args
  of 13:21 (scratch, resume_model).
- 16:02: E21 launched: script octa/tools/wf/macular-vessels.js, args only=harness, bed_proto =
  octa/macula/bed_proto_snapshot (in args/), run id wf_f10395cd-75b. Next modes of the same script:
  only=candidates with args.harness = the harness result (dissolve and branches in parallel, then a judge),
  only=engine. After a restart while the harness runs: fresh launch with the same args and a restart note.

## Added 16:39 UTC 3 Dec
- E14 capillaries base: resumed 16:35 as wf_964a4cf6-8a1 (task wuiyklivn) with scriptPath .../workflows/scripts/capillaries-base-packages-wf_964a4cf6-8a1.js, resumeFromRunId wf_964a4cf6-8a1, args {scratch, resume_document}. Stage: document (then review:specification, review:maintainer, fix, check). To resume again: same call; the resume_document text is in the transcript (search "RESTART NOTE FROM THE COORDINATOR" near 16:35).
- E18 instrument: integrate:b done 16:36 (wip/octa-instrument at fb39a18 in wt/octa_base); build:wp5 running in wt/octa_wp5 (branch wip/octa-wp5).
- E19: sets:make done 16:29; transfer:runs running. E20: judge:combined-a done 16:32 (octa/round3/judge_a_result.json); build:refine running; note for it octa/round3/NOTE_FROM_THE_COORDINATOR_1639.md.
- Renice loop (task bhc1nkluj) ends about 16:55: restart with run_in_background, timeout 7200000.

## Added 16:48 UTC 3 Dec
- E15 wf_52d287a1-17f: COMPLETE (verify:answer returned about 16:46). Report octa/continuity/verify/verify_answer.md. Notes passed: octa/round2/judging/render/NOTE_FROM_THE_COORDINATOR_1643.md, octa/round3/NOTE_FROM_THE_COORDINATOR_1643.md, octa/macula/NOTE_FROM_THE_COORDINATOR_1643.md. Log: row E15 done, H12 supported in part, decision D13.
- E22 laws of a look on raw data: wf_745276d2-c1d (task w8vgemwwn), script .../workflows/scripts/laws-of-a-look-on-raw-data-wf_745276d2-c1d.js, args {scratch, notes}. Stages raw:measure -> raw:verify. Folder octa/rawlaw/. To resume: same scriptPath + resumeFromRunId wf_745276d2-c1d + same args (a cut measure stage restarts and reads its own log.md, as its prompt says).
- Planned next (E23), when the renderer update E16 and its check have returned: fit speckle_cv and overlap_b together per device on REAL LAYOUTS (Giarratano tracings 1-21 fit / 22-30 check and ROSE-1 training labels rendered through the chain against their own pictures; numbers only), looks limit 7, PLEX Elite from CV 0.30 on AROMA; then floor/white/deep again; independent check; a density probe for N3 (superficial bed thinned to 20 and 15 mm/mm2 without blind ends). Then the panels with round 3's refined pattern included.

## Added 17:57 UTC 3 Dec
- E21 harness wf_f10395cd-75b: COMPLETE 17:55 (result octa/macula/harness_result.json; 396 checks; start table octa/macula/harness/start_table.md).
- E21 candidates: wf_02726e4a-8a1 (task w1ow2u0lx), scriptPath octa/tools/wf/macular-vessels.js, args {scratch, only:'candidates', bed_proto: octa/macula/bed_proto_snapshot, harness: <compact object>, notes}; the args are in the transcript (dump with octa/tools/wf/dump_workflow_args.py into octa/tools/wf/args/). Stages: macula:dissolve || macula:branches -> macula:judge. To resume after a cut: same scriptPath + resumeFromRunId + the SAME args (a cut candidate restarts; tell it in a note file octa/macula/NOTE_FROM_THE_COORDINATOR_<time>.md to read its own log.md and go on).
- Still to launch for E21 when the machine has room: only:'engine' (a study in a copy of the growth engine).
- Notes passed since: octa/round2/judging/render/NOTE_FROM_THE_COORDINATOR_1744.md and _1745.md (raw-data findings on the look; one optional bounded test).

## Added 18:18 UTC 3 Dec
- E22 wf_745276d2-c1d: raw:measure DONE 18:11 (octa/rawlaw/raw_answer.md; result saved as octa/rawlaw/measure_result.json); raw:verify running. Reading that matters: I2's law holds on raw data; under the maximum D17's looks hold and I1 does not (capillary over wide vessel 0.68-0.81 measured; 0.74 specification; 0.57 with I1+I2). Decision D13 points 1 and 2 held until the check returns. Note to the renderer update: octa/round2/judging/render/NOTE_FROM_THE_COORDINATOR_1816.md (asks for form 'v').
- E14 wf_964a4cf6-8a1: document done (commit f9f16fe on wip/capillaries-base; 1,321 tests); review:maintainer done 18:12; review:specification running.
- E23 not launched: waits for E22's check (about 19:45) and E16's update.
- Check-in armed for 18:46 (restart the renice loop then).

## Task ids of the running workflows (for TaskStop), found 18:47 UTC 3 Dec
E14 wf_964a4cf6-8a1 = wuiyklivn; E16 wf_c92d5541-2f3 = w6amc0au1; E18 wf_d34bafe0-5de = wlwinet5e; E19 wf_8d7bb56d-4bb = wcrz0ob47; E20 wf_05f6b0f0-57b = wu0qoint3; E21 wf_02726e4a-8a1 = w1ow2u0lx; E22 wf_745276d2-c1d = w8vgemwwn.

## Added 18:45 UTC 3 Dec: E19 restarted with priority
- WHY: its training queue waited for a load of 4 or less and had 8 of 54 trainings in 130 minutes. Stopped task wcrz0ob47 at 18:44 (no training in flight; the queue was ended by its STOP file and a signal; lock and STOP removed).
- RESUMED 18:45 as the same run wf_8d7bb56d-4bb, NEW task id w6kwv52ph, scriptPath octa/tools/wf/judge-round2-part2-resume.js (a generated copy of judge-round2-part2.js with the original notes embedded as ORIGINAL_NOTES, so that sets:make replays from the journal whatever args are passed; transfer:runs and transfer:verify take args.resume_runs / args.resume_verify). Args: {scratch, only:'transfer', tag:'r2', resume_runs, resume_verify} (in the transcript). sets:make replayed from cache (checked in the journal); transfer:runs started anew.
- New rule for E19: no load check, trainings at nice 5 (everything else at nice 15), deliver when the queue ends or at 23:45 UTC with what is there.
- To resume E19 again: same scriptPath + resumeFromRunId wf_8d7bb56d-4bb + the SAME args as this call (dump with dump_workflow_args.py).
- RENICE LOOP: ended at its two-hour limit at 18:41 and is NOT restarted (the harness says a command that had the longest limit is not to be started again). Instead: one renice pass at every check-in (the one-liner of octa/tools/renice_compute.sh without its loop), EXCLUDING the trainings of E19 (processes whose command holds evaluate_simulated.py or run_queue.py), which are to stay at nice 5.
- First numbers of E19 (its own, unverified; OCTA-500 large vessels, Dice at the graders' marked fraction; best filter 0.812): slab of both 0.828/0.831 (units, two seeds), 0.825 (lobules), 0.828 (sprouts); superficial slab 0.791/0.797 (units), 0.798 (sprouts); the pilot's sets 0.802 to 0.814; kreitnerstroke 0.834.

## Added 19:06 UTC 3 Dec
- E22 wf_745276d2-c1d: COMPLETE 19:03 (octa/rawlaw/raw_answer.md, octa/rawlaw/verify/raw_verify.md; results saved as measure_result.json, verify_result.json). Verified: the law of one look (Weibull, CV by estimator), depth correlation by band, tail by calibre with own grain, no limit of looks in the light. NOT decided by raw data: D17 against I1 (open; to be fitted on pictures together with CV, looks_max, overlap_b, speckle_depth_um). Consequences for the specification: octa/design/NOTE_instrument_amendment_1905.md. Notes to the renderer update: 1816 (claimed too much) corrected by 1905.
- E23 to launch when a slot is free and the load allows: forms from the amendment note; candidates D17+I2, I1+I2, and a form that follows the light (looks along lumen and tail to the slab's border, length per look of the band).

## Added 19:09 UTC 3 Dec
- E23 'the instrument's forms and numbers on pictures of real layouts': LAUNCHED 19:09 as wf_9415422f-a0b (task wm14tjki3), scriptPath octa/tools/wf/instrument-forms.js, args {scratch, notes}. Stages: forms:tool -> forms:fit -> (forms:verify || forms:content). Folder octa/forms/ (ROSE-derived arrays only under octa/restricted/forms/). To resume: same scriptPath + resumeFromRunId wf_9415422f-a0b + same args; a cut stage reads its own log.md.
- E14 wf_964a4cf6-8a1: both reviews done (15 + 17 findings; one defect: measurements outside the network answer 0; the honeycomb names in tissue.STREAMS flagged); fix running since 19:05; then check.
- PANELS POSTPONED (decision D14): every simulated tile is told at once by tells that are known and being worked on (the trees' thin vessels: E21; the nerve-fibre bed: round 3 third stage; the instrument's forms: E23). Panels run when those are in, with the refined pattern, not tonight.
- New working limit for the machine: at most 8 agents beside the training queue of E19 (which keeps its priority).

## Added 19:47 UTC 3 Dec
- E21 'branches' DONE 19:43 (octa/macula/branches/, result octa/macula/branches_result.json): halves the spokes, lowers the closed share, cannot reach real counts; says the remaining fault is the engine's trunks. 'dissolve' still running; then macula:judge (same run wf_02726e4a-8a1, task w1ow2u0lx).
- E21 ENGINE part LAUNCHED 19:47 as wf_b152c9c4-3c1 (task wvhbz3bi9): scriptPath octa/tools/wf/macular-vessels.js, args {scratch, only:'engine', bed_proto: octa/macula/bed_proto_snapshot, notes}. Folder octa/macula/engine/ (a copy of the package source; nothing of it goes into the package without the owner's decision). To resume: same call with resumeFromRunId.
- E18: integrate:c done 19:37; document running.
- E19 at 19:44 (22 of 54 trainings; own numbers, unverified): OCTA-500: second label rule (large2) own 0.862/0.865, graders 0.868/0.867; form 'all' inner own 0.806/0.810, graders 0.836/0.837; ROSE-1 superficial: all round 2 sets 0.691 to 0.704 at the graders' fraction (filter 0.740); Giarratano 0.838 to 0.856 (filter 0.861). Patterns differ by at most 2 points; label rule and slab by 3 to 4.

## Added 19:53 UTC 3 Dec
- E24 'a grader model for OCTA labels' (decision D15, hypothesis H16): LAUNCHED 19:53 as wf_7d3fa587-615 (task wrg0i0m22), scriptPath octa/tools/wf/grader-model.js, args {scratch, notes}. Stages grader:rules -> grader:runs (trainings through a queue of its own, AFTER E19's queue has ended; never two trainings at once) -> grader:verify. Folder octa/grader/ (ROSE-derived arrays only under octa/restricted/grader/). To resume: same scriptPath + resumeFromRunId wf_7d3fa587-615 + same args.
- E21: 'dissolve' done about 19:50; macula:judge running (same run wf_02726e4a-8a1).
- PLAN TO HOLD THE MACHINE AT 8 AGENTS: when E16's update returns, stop its workflow before the check (task w6amc0au1; the renderer check is postponed with the panels); when E18's document stage returns, stop it before the two reviews (task wlwinet5e; resume from its journal after E23 has decided the instrument's forms). Both resume from their journals with the same script and args.
- E19 validation-part readings of large2 (from octa/round2/judging/transfer/results.json): own 0.861 / 0.863, at the graders' fraction 0.864 / 0.864 on the 10 validation eyes the rule was not set on.

## Added 20:04 UTC 3 Dec
- E20 round 3 wf_05f6b0f0-57b: COMPLETE 20:00 (judge:combined-b; result octa/round3/judge_b_result.json; report octa/round3/judging/anatomy_b/report.md; sheets .../anatomy_b/pictures/sheets/). Verdict: every rule kept; fit to stand as the pattern; owed: nerve-fibre bed by rule 3.6, places and pathways for flow, a stated bound for growth; in pictures no nearer to real than sprouts.
- Queue of launches (limit 8 agents; now 8: E14 fix, E16 update, E18 document, E19 runs, E21 judge, E21 engine, E23 tool, E24 rules): (1) round 3 third stage = nerve-fibre bed by rule 3.6 on octa/round3/combined/proto (builder then judge); (2) the capillary specification rewritten around the round 3 pattern (after E21's judge gives section 4), then its package work packages. Free slots by stopping E16 before its check and E18 before its reviews when their running stages return.

## Added 20:24 UTC 3 Dec
- State: all eight agents in their stages (E14 fix, E16 update, E18 document, E19 runs: 30 of 54 trainings, E21 judge, E21 engine, E23 tool, E24 rules). Nothing returned since 20:00.
- First readings from inside running stages (each the agent's own, unchecked) are in the log: E23 (rendered real layouts are 3 to 4 um too narrow in their ridges under all three forms; smoothing joins the joint fit; most beading is layout; new hypothesis H17), E24 (Giarratano's label is close to one grey cut of the raw export; ROSE-1's thin lines are a choice the picture does not explain; ROSE-1 deep is a ring of 0.2 mm), E21 engine (the template round the fovea makes the spokes; a variant with ring vessels caught by looking).
- Check-in armed for 20:52. Picture sent 20:24: octa/forms/sheets/first_look.png.

## Added 20:30 UTC 3 Dec
- E26 'capillary specification, version 3, around the round 3 pattern, with the plan of the port' LAUNCHED 20:30 as wf_8ee411f0-4a6 (task wg3hduk7a), scriptPath octa/tools/wf/capillary-spec-v3.js, args {scratch, base_worktree: wt/cap_base, notes}. Stages write:spec-v3 -> (review:text-against-code || review:as-a-builder) -> fix:spec-v3. Folder octa/design/v3/ (capillaries_spec_v3.md, port_map.md, log.md, findings.md). A ninth agent beside the limit of eight: it reads and writes and computes next to nothing. To resume: same scriptPath + resumeFromRunId wf_8ee411f0-4a6 + same args.
- After it: the port of the prototype into the package with octa/tools/wf/build-packages.js (waves from the returned work packages) on top of the merged capillary base (E14).
- E25 (not launched; waits for a free place because it computes): round 3 third stage, the nerve-fibre bed by rule 3.6: scriptPath octa/tools/wf/round3-nfl.js, args {scratch, notes}; folder octa/round3/nfl/ (build/, judge/).

## Added 20:54 UTC 3 Dec
- E14 wf_964a4cf6-8a1: fix DONE 20:50 (commit 6acab4b on wip/capillaries-base; 1,362 tests; summary in the journal); check running. When the check says 'ready to merge': merge into claude/vivarium-simulation-modernize-ibx4a5, whole suite on the merged tree at nice 15, push with retries, no PR.
- TO DO AT INTEGRATION of the instrument branch (wip/octa-instrument) with the merged base: the base's fix changed two defaults of the layer model (elm_to_bm (77.0, 14.0, 1.0); rpc_sheet_blend 20 um) and the range of Layers.fibre_axis ([0, pi)); z_elm, z_ez, z_rpe of every eye move (2 um at the fovea), so slabs cut by z_rpe and pinned values of the instrument's tests have to be measured again. Note for the specification writer (E26): octa/design/v3/NOTE_FROM_THE_COORDINATOR_2053.md.
- E19: 37 of 54 trainings at 20:53. E26 writer at work (octa/design/v3/log.md).
- Licence correction 20:32: the raw volume (figshare 30334420) states no licence; inventory, both logs and the amendment note corrected (octa/data/_logs/mgh_raw_volume_licence_and_citation_2032.md).
- Pictures sent: 20:24 forms/sheets/first_look.png; 20:54 macula/judge/sheets/look_big_real_dissolve_branches.png.

## Added 21:26 UTC 3 Dec
- E18 wf_d34bafe0-5de: document DONE 21:06 (commit 9906f30 on wip/octa-instrument; 2,162 tests, 2,160 pass, the 2 failures are in base files and mended on wip/capillaries-base at 6acab4b); its two reviews STARTED 21:07 before I could stop the run, and I let them run (most of what they read does not depend on E23). So 10 agents run: E14 check, E16 update, E18 review x2, E19 runs, E21 judge, E21 engine, E23 tool, E24 rules, E26 writer. E25 (nerve-fibre bed) stays unlaunched until E16 has ended AND the reviews of E18 are back.
- AT THE MERGE of the two branches: docs/model.md section 12 and docs/validation.md section 7 exist on both branches with different content (the instrument's '12. The OCTA instrument' against the base's '12. The base for depth and capillary beds'): one is renumbered with every cross reference (the document stage of E18 lists them in its result).
- E19: 45 of 54 at 21:25. Deep rows in (0.62 to 0.66 own, 0.66 to 0.72 at the graders' amount; filter 0.367): read narrowly (code/prose/q6.md).
- E24: rules fitted (out/rules.json), read once on validation parts (out/rules_val.json), 14 label sets made (136 MB), five sheets (octa/grader/sheets). Its own bound: on ROSE-1 superficial the rule has Dice 0.66 with the graders, below the filter.
- E21 engine: finalists (octa/macula/engine/sheets/eye600[12]_finalists.png); candidate ref40_f15_tm1_nt (closing stage); a stricter form with refine_hold running.
- PLANNED E27, after E24's trainings: the few-label test of protocol section 7 on validation parts (pre-trained on the best simulated set against from scratch, the earlier simulator and the null set; k = 1, 5, 20; three draws).
- Pictures sent: 21:25 octa/macula/engine/sheets/eye6001_finalists.png.

## Added 21:28 UTC 3 Dec
- E27 SCRIPT WRITTEN (not launched): octa/tools/wf/few-labels-dev.js, args {scratch, notes, sets: {octa500_3m: [tags], rose1_svc: [tags], giarratano: [tags], rose1_dvc: [tags]}}; stages few:build -> few:runs -> few:verify; folder octa/eval/few_dev/. The few-label test of protocol section 7 in a development form (k images from the training part, scored on the validation part; test parts untouched). Launch when E24's trainings are under way or done (its build stage does not train; its queue waits while any other process has PyTorch loaded). Choose the sets from the zero-shot tables then (E19 results.md; E24's results): at 21:25 the best by test were r2_sprouts_loss_inner_large2 / r2_units_loss_inner_large2 (OCTA-500), r2_sprouts_all_svc (ROSE-1 superficial), r2_lobules_loss_svc and r2_units_all_svc (Giarratano), r2_lobules_loss_dvc (ROSE-1 deep).
- Preprint of the raw volume: a second retry refused (HTTP 429 at bioRxiv, 500 at Europe PMC); left for another day.

## Added 21:45 UTC 3 Dec: the branch claude/octa-prototypes (the user said yes at about 21:30)
- WHAT: a screened copy of octa/ (code, documents, logs, small summary tables; no pictures, arrays, networks, weights, data sets, nothing ROSE-derived, nothing derived from the raw volume, no third-party text or code) on a separate ORPHAN branch claude/octa-prototypes of the PUBLIC repository. Task #42.
- HOW: backup/stage.py SOURCE STAGE [--extra-deny FILE] [--extra-allow FILE] (allow-list by kind of file, deny-list of folders, content checks, addresses of persons replaced). First staged copy: backup/stage/octa (6,268 files, 63 MB; made with backup/stage_v1_as_reviewed.py). The script was extended afterwards (own files of octa/data; address removal): stage the final copy into backup/stage2/, NEVER into backup/stage while reviewers read it.
- SCREENING: workflow wf_7fa7eb49-566 (task wa5jo85pb), three reviewers: data derived from real pictures (backup/review_data/report.md), third-party text and code, secrets, personal details (backup/review_third/report.md), completeness (backup/review_complete/report.md; runs after one of the first two, two agents at a time).
- THEN: apply their 'remove' lists as backup/extra_deny.txt and their 'needed_but_left_out' (only parameters, simulated material or plain numbers) as backup/extra_allow.txt; stage into backup/stage2; add backup/extra/ (README.md with SNAPSHOT_TIME filled in, package_side_branches/*.diff of wip/capillaries-base 6acab4b and wip/octa-instrument 9906f30 against 3c41a5f, staging/stage.py); regex scans for secrets and addresses again; ONE final independent check of stage2 (go or no go); copy into the worktree wt/prototypes_branch (an empty orphan branch claude/octa-prototypes is checked out there; the name is free on the remote); commit with the two trailer lines; git push -u origin claude/octa-prototypes with retries. Tell the user what is in it and what is not, and that the branch is public.
- LATER: refresh at milestones with the same script and scans (new commit on that branch).
- E23: forms:tool DONE 21:29 (octa/forms/tool_answer.md); forms:fit running. In the log.
- Chart script for the end of E19: octa/updates/e19_final.py RESULTS_JSON OUT_PNG (draft looked at 21:44; run when 54 of 54).

## Added 22:05 UTC 3 Dec
- E19 wf_8d7bb56d-4bb: QUEUE ENDED 22:00:46 (54 of 54, none failed); the runs stage writes its results, then transfer:verify. Final chart: octa/updates/e19_final.png (script e19_final.py RESULTS OUT), sent 22:01.
- E21 candidates wf_02726e4a-8a1: COMPLETE 22:03. Judge: octa/macula/judge/judge_answer.md (verdict section 10; text for section 4 of the specification in section 11): the drawn table of 'dissolve' as an interim rule with declared misses. Note for E26: octa/design/v3/NOTE_FROM_THE_COORDINATOR_2204.md.
- E21 engine wf_b152c9c4-3c1: COMPLETE 22:02 (octa/macula/engine/engine_answer.md; patch variants/engine_study.patch; best variant ref40_f15_tm1_nt_hold; recommendation: the closing stage in the engine, off by default). UNVERIFIED. Independent check LAUNCHED 22:02:50 as wf_f1ea3d0d-909 (task w8bagoi7l), script persisted at .../workflows/scripts/verify-engine-study-wf_f1ea3d0d-909.js, args {scratch}; folder octa/macula/engine_verify/ (engine_verify.md). THE ENGINE QUESTION GOES TO THE OWNER when the check is in (default until then: no engine change in the package).
- E16 wf_c92d5541-2f3: tool:renderer-update DONE 22:00 (renderer version 2: octa/round2/judging/render/octa_render.py, update.md, README.md); the run was STOPPED by me at 22:03 (task w6amc0au1) just after tool:renderer-check had started (panels and that check are postponed, D14). To take it up again: same script and args with resumeFromRunId wf_c92d5541-2f3 (the update replays from the journal).
- E23 wf_9415422f-a0b: forms:tool DONE 21:29; forms:fit running.
- E26 wf_8ee411f0-4a6: write:spec-v3 DONE (octa/design/v3/capillaries_spec_v3.md, 3,779 lines; port_map.md); the two reviews running; then fix.
- THE PREPRINT of the raw volume: the owner supplied the PDF (kept under octa/data/_user_supplied/preprint_jie2026/, never copied anywhere; the link they gave is not written down anywhere). Read: scan geometry confirmed to 2 % (5.24 um per A-line, 11.2 um per place; the paper's '5.5 x 5.5 mm' contradicts its own 9.2 degrees); no licence named. Recorded in octa/data/_logs/mgh_raw_volume_licence_and_citation_2032.md, octa/rawlaw/NOTE_FROM_THE_COORDINATOR_2200.md, the amendment note, both logs.
- The owner asked why 'pre-training': answered; from now on 'trained on simulated data alone' for the zero-shot runs (E19, E24) and 'pre-training' for the few-label test (E27). In row E19 of the log.
- WAITING: E25 nerve-fibre bed (launch when the screening of the prototypes copy has ended: its three agents free the place); E27 few-label test (after E24's trainings have started).

## Added 22:06 UTC 3 Dec
- E25 'the bed of the nerve fibre layer by rule 3.6 on the refined round 3 prototype' LAUNCHED (time in the line above from the dump: see octa/tools/wf/args/) as wf_e27c6125-e51 (task w0fwfk22c), scriptPath octa/tools/wf/round3-nfl.js, args {scratch, notes}. Stages build:nerve-fibre-bed -> judge:nerve-fibre-bed. Folder octa/round3/nfl/ (build/, judge/). To resume: same scriptPath + resumeFromRunId wf_e27c6125-e51 + same args.

## Added 22:23 UTC 3 Dec: THE CAPILLARY BASE IS ON THE DEVELOPMENT BRANCH
- E14 wf_964a4cf6-8a1: COMPLETE (check returned 22:20: 'ready with small fixes'; all 32 findings closed, 34 mutants killed, whole suite 1,362 passed, formatting clean, existing outputs unchanged in three comparisons; scripts and logs of the check in final_cap/). MERGED by fast-forward at 22:22: claude/vivarium-simulation-modernize-ibx4a5 = 6acab4b (same tree as wip/capillaries-base), PUSHED 22:22 (remote at 6acab4b; no open pull request on the branch; the repository's update-readme workflow ran on the push: if it adds a commit, fetch and merge before the next push).
- THE SMALL FIXES the check asked for (one defect in vnv/capillary_anatomy.lengths_about_the_zone on fields under 2 mm; three missing tests): workflow wf_c6a242d0-bf3 (task wlggs051h) launched (see args/ for the time), fix:small -> check:small, branch wip/cap-small-fixes in wt/cap_fix. When 'ready to merge': fast-forward the development branch, push.
- CARRIED FROM THE CHECK: the specification has to take over elm_to_bm (77, 14, 1.0), rpc_sheet_blend 20 and the format rules (E26 has the note of 20:53); the owner should confirm the two changed defaults and settle 79 against 77.4 um (ELM to Bruch's membrane, outer ring) from the paper; the three cached networks of test 55 (63 MB in ~/.cache/vivarium_eye_vessels/capillary_networks) need a durable home or the three tests are skipped everywhere else.
- An out-of-memory kill at 21:52:05 (a python process of 8.2 GB, pid 25872, inside this session's memory group): probably a reviewer of the prototypes copy that hashed too much at once; nothing of the checks failed. Watch memory at check-ins (free -m; the cgroup limit is below the machine's 16 GB).

## Added 22:48 UTC 3 Dec: the prototypes copy, state before the final staging
- backup/stage.py REWRITTEN by the two reviewers' rules (the reviewed version is stage_v1_as_reviewed.py): summary words on whole parts of a name; data files named after real sets out; raw-volume rule for any data file that names the volume; JSON, text, document, code and CSV limits (the reviewer's 16 planted cases in review_data/rule_tests are all refused now); a gate for secrets, file-share links, private documents and home paths (exit code 3; tested on synthetic text); names of scans replaced (patterns in the script, exact names from backup/private/private_names.txt, made by private/make_names.py from the data folders); passages cut (--cuts); files identical to the reviewed copy are kept as reviewed (--reviewed stage/MANIFEST.tsv) and only new or changed files meet the stricter rules.
- CALL: nice -n 15 /opt/vev/bin/python -I stage.py $N/octa $N/backup/stage2/octa --extra-deny extra_deny.txt --extra-allow extra_allow.txt --reviewed stage/MANIFEST.tsv --cuts cuts.tsv --private-patterns private/private_patterns.tsv --private-names private/private_names.txt (2.5 minutes). backup/private/ is NEVER staged or published (identifiers of the private documents, the names of scans).
- Trial 2 (22:43 to 22:46): 6,650 files, 67.9 MB, gate clean, 2 passages cut, names replaced in 17 files, addresses in 4.
- LISTS: extra_deny.txt (the reviewers' removals: aroma_table.json, mgh_look.log, rawlaw/verify/log.md, twigs measure_pictures.log, research/_scripts/log/*; plus the superseded inventory copy and the two whole copies of the package repository under macula/engine_verify/head_check); cuts.tsv (data/inventory_checked.md: the bullet 'Outside DATA/' and section 7 'For a person to decide'); extra_allow.txt (empty until the completeness reviewer returns).
- LICENCE OF THE RAW VOLUME: read once more as raw JSON at 22:41 (license value, name and url are null). The wrong 'MIT' was corrected in eleven working files (rawlaw/raw_answer.md, rawlaw/code/README.md, rawlaw/code/stage2_maps.py, rawlaw/verify/code/README.md, continuity/verify/verify_answer.md, continuity/verify/code/mgh_look.py, continuity/verify/NOTE_FROM_THE_COORDINATOR_1602.md, data/inventory.md, data/_logs/inventory_head.md, data/_logs/final_table.md, data/_scripts/build_inventory.py); data/inventory.json was not regenerated.
- NEXT: when screen:complete returns, its allow list -> extra_allow.txt; final staging into stage2; assemble.py STAGE2 extra backup final SNAPSHOT_TIME -> backup/final (README from extra/README.md); delta.py stage/MANIFEST.tsv stage2/MANIFEST.tsv final_check/delta; ONE final check as a workflow with two lenses (data; third-party, secrets, personal details, passages for the owner, README truth) on backup/final; removals with finalize.py FINAL REMOVALS (no re-staging after the check: the tree that is pushed is the tree that was checked, less removals); then copy into wt/prototypes_branch, commit, push.
- E25 wf_e27c6125-e51: its builder's work/through.py was killed by the memory limit three times (22:45 to 22:47, about 13 GB each); note octa/round3/nfl/NOTE_FROM_THE_COORDINATOR_2246.md asks for work in pieces under 4 GB.
- Picture sent 22:45: macula/engine_verify/sheets/pole_6001.png (the engine check's own drawing, eye 6001 unchanged and with the closing stage). Log at rev 251. Check-in armed for 22:57.

## Added 22:56 UTC 3 Dec: the last check of the prototypes copy is running
- screen wf_7fa7eb49-566: COMPLETE (the third reviewer, completeness, returned about 22:55; its report is backup/review_complete/report.md). Acted on: 17 workflow scripts that were stored only in the session's folder copied to octa/tools/wf/from_session/ (not the one that updates a private document); octa/tools/ENVIRONMENTS.txt; .out files of the judges' folders and checksum files copied as logs; its allow lists A, A2 and B1 (348 files, 11 MB) are backup/extra_allow.txt. NOT taken: its list B2 (9 tables that name ROSE) and the 136 run records named after ROSE: for the owner to decide.
- FINAL STAGING 22:52 to 22:55 (snapshot time 22:52, in backup/snapshot_time.txt): backup/stage2 (8,018 files, 80.5 MB; gate clean; 2 passages cut; names replaced in 17 files, addresses in 4). ASSEMBLED: backup/final (8,035 files with README.md, staging/, package_side_branches/, the lists). Delta against the reviewed copy: backup/final_check/delta (1,834 new, 92 changed, 84 gone).
- THE LAST CHECK: workflow wf_ef874156-942 (task wih8u9vrc), script backup/final_check/prototypes-final-check.js, args {scratch, final, reviewed, delta, work}; two checkers in parallel (check:data-from-real-pictures; check:third-party-secrets-owner-readme), each returns go / go after the removals listed / no go with must_remove, must_fix, readme_wrong.
- AFTER IT: removals with backup/finalize.py backup/final REMOVALS_FILE (no re-staging: the tree that is pushed is the tree that was checked, less removals; small mends of README.md by hand if it is found wrong); then rsync backup/final/ into wt/prototypes_branch (orphan branch claude/octa-prototypes), git add -A, commit with the two trailer lines, git push -u origin claude/octa-prototypes (retries); tell the owner what is in it, what is not (B2 and the records named after ROSE; the passage for the owner; the raw volume's outputs), that it is public; log rows D17; task #42.

## Added 23:06 UTC 3 Dec: THE ENGINE CHECK RETURNED, no engine change
- wf_f1ea3d0d-909 COMPLETE (about 23:02; report octa/macula/engine_verify/engine_verify.md, 38 sheets in sheets/). The study's counts stand on its eight eyes; off, 18 eyes are equal to the last bit and 1,112 tests of the development branch pass against a patched copy. NOT in the study: wide vessels at the rim of the avascular zone in about a third of the eyes (seed 2001: an artery of 50 to 60 um at 0.40 mm; the package's own card: 1 -> 5 of 14 eyes more than two tolerances too near), 7.4 % of the held vessels within 2.4 mm fall out of the node table, thin vessels turned round the fovea, drawn macula thinner by 12 to 23 %, 'nothing beyond 4 mm' does not stand, the patch has three switches and a trap in its defaults and fails black.
- DECISION (mine, told to the owner, who can overrule): no engine change in the package now; way B is out; way A only after a bounded variant has been tried outside the package (task #44, E28: thin channels bound to the territory of the photographed vessel they hang on; refine_template 0; thirty eyes, judged by the tail and by looking, with an independent check). Section 4 of specification v3 stays the drawn table of 'dissolve' (note octa/design/v3/NOTE_FROM_THE_COORDINATOR_2306.md for E26's fix stage).
- Picture sent 23:06: macula/engine_verify/sheets/wide_2001.png, with the correction of the 22:45 caption (held vessels keep their parent, not their width).

## Added 23:30 UTC 3 Dec: E19 CHECKED
- E19 wf_8d7bb56d-4bb COMPLETE (transfer:verify returned about 23:27; report octa/round2/judging/transfer/verify.md, its work in transfer/verify/). Verdict: accept results.md as the measurement on the development parts, with corrections before it is quoted. 1,670 of 1,671 cells made again; 54 of 54 records to the last digit from the weights; two trainings bit for bit. Q1 slab stands (+3.5 at the graders' fraction), Q4 label stands (+3.7), Q2 pattern stands as a negative answer, Q3 form in sign only, Q5 renderer in sign only, Q6 deep slab as a reading of four trainings. NOT: the three gains together; 'above the earlier simulator' is the label rule, not the pictures (under the pilot's rule the earlier simulator has 0.831 in the rows against our 0.751 to 0.811, and 0.834 against 0.826 to 0.837 at the graders' fraction).
- DISCLOSURES for the test parts: the checker listed the OCTA-500 test folder's files for format (no pixel read); a sheet restricted/_sheets/rose1_test_01_05_08.png of 2 Dec 19:28 (before the splits) shows three ROSE-1 test images by its name: moved to restricted/_sheets/_test_part_do_not_open/, note octa/eval/NOTE_FROM_THE_COORDINATOR_2329.md; the final comparison on ROSE-1 has to say it and give its score with and without 01, 05, 08.
- CONSEQUENCE for E27 and the next sets: take the slab of both and the second label as given; do not expect the 'all' form to add more than about a point; the open question is the pictures themselves (H16), which the few-label test and the grader model (E24) address.
- Log at rev 258 (rows E19, E21, E18, E26 and 'Last update' brought up to date between 22:48 and 23:31).

## Added 23:56 UTC 3 Dec: THE LAST CHECK RETURNED 'go after the removals listed' (both lenses); mends made; a check of the mends runs
- wf_ef874156-942 COMPLETE (data lens 23:29, second lens 23:43). Found nothing that holds data of a real picture, no secret, no private identifier, no third-party text or code. Named: a stray cache file in staging/ (a checker's own); five tables with one score per ROSE-1 image under general names; the first inventory and three companion files (remarks on what other people posted, a reading of licences for the owner, the address of a file on a university's cloud share: a hole of the gate); the date and time of one examination; nine short hashes of scan names in five files; a depth series of the raw volume; questions to the owner about licences in both specifications and 13 copies; words of the owner quoted in two workflow scripts of mine, with 'his'; 'he' for a caller in four renderer documents; a clause on a repository of other people; leftovers of the wrong licence entry; 16 README statements.
- DONE (23:50 to 23:53): backup/final_before_mends = the checked tree; backup/mend_final.py backup/final private/private_names.txt (36 files mended, 9 short hashes replaced by aroma_scan_1..9; the script quotes what it takes out and is NOT published); backup/finalize.py backup/final backup/final_check/removals.txt (10 files out; lists and counts brought into line; 8,008 files of octa/, 79.5 MB; 8,027 files in the tree). Beyond what was asked I took out of data/inventory_checked.md the column 'what we may do with it', the paragraph on a download that did not stay and the row of that record, and removed grader/work/border_reading.log. My own scan of all 8,027 files afterwards: gate, private patterns, names, short hashes, share links, pronouns clean; 'dated names' only of the synthetic set of Kreitner et al.
- CHECK OF THE MENDS: workflow wf_728e2ed3-e76 (task wnllftxf8), two checkers (the changes are those asked; the README and lists are true and nothing of the named kinds is left). On 'go' from both: rsync backup/final/ into wt/prototypes_branch, commit, push. On a problem that blocks: mend it and look at that mend myself (no further round unless it is more than a wording).
- SOURCE: octa/tools/wf/few-labels-dev.js mended in the source too (the quoted words and 'his'). The other mends exist only in the copy: at the next refresh assemble, then mend_final.py (its counts will have to be brought up to date), then finalize.py.
- FOR THE NEXT REFRESH of stage.py: the gate should know self-hosted cloud shares (/index.php/s/), short hashes of private names, dates and times of examinations; a mends file instead of the one-off script.

## Added 00:25 UTC 4 Dec
- SMALL FIXES OF THE BASE wf_c6a242d0-bf3: COMPLETE 00:17, verdict 'ready with small fixes' (code right; three test lines missing; six optional; follow-up: ring_speed should refuse its plateau band on a small field). Done by me in wt/cap_fix (uncommitted at 00:25): the three and the six test lines, and ring_speed refusing a plateau the network does not hold (one line, one docstring sentence, one test line that failed before the change). Test file 74 passed with PYTHONPATH=wt/cap_fix/src (NOTE: without it /opt/vev imports the main checkout's package, not the worktree's); black and isort clean. Whole suite started 00:24 (scratchpad/cap_fix_work_suite_0024.log; task bdov2ooxv waits for it). Then: commit, fast-forward the development branch, push, log row E14.
- E24 wf_7d3fa587-615: grader:runs returned 00:10 with 14 of 30 trainings (the queue is LEFT RUNNING with the other 16, about 80 minutes; so E27 still waits); grader:verify running. Its own reading: a label read from the picture moves the row because its network marks about the graders' amount; at equal amount it is level or behind for capillary-level labels; the best row of any simulated set on OCTA-500 is large2 cut by lumen on the standard pictures: 0.878 (filter 0.812; all real labels 0.909). Unchecked.
- E25 wf_e27c6125-e51: build:nerve-fibre-bed returned 00:23 (octa/round3/nfl/build/design.md): the bed laid again by rule 3.6 as one module, straight along the fibres, 20.6 mm/mm2 at 2 mm nasal against a target of 21.0, all five rules hold on macular fields; two of three disc fields keep vessels on no way and are not delivered; 14 departures from the rule's text listed. judge:nerve-fibre-bed running.
- E23 wf_9415422f-a0b: forms:fit returned 23:50 (octa/forms/fit/fit_answer.md); forms:verify and forms:content running. Picture sent 23:58 (forms/fit/sheets/check_forms.png).
- Check of the mends of the prototypes copy wf_728e2ed3-e76: running since 23:56.

## Added 00:48 UTC, 4 Dec

- **Small fixes of the capillary base: MERGED AND PUSHED.** Branch wip/cap-small-fixes, commits 8894286 and
  3cbe420 (a band about the zone, and the plateau of ring_speed, are refused where the network does not hold
  them; three assertions more). Whole suite on the fix branch: 1366 passed (22:37 min under load, log
  $N/cap_fix_work_suite_0024.log). Development branch claude/vivarium-simulation-modernize-ibx4a5 fast-forwarded
  and pushed: local = remote = 3cbe420.
- **E29, the port of the capillary pattern (task #45): RUNNING.** Run wf_1c3bab99-32e, task wyk6ylk43, script
  $N/octa/tools/wf/capillary-port.js (written by make_capillary_port.py 3cbe420 from build-packages.js: the port's
  arguments are in the file as PORT; launch args are laid over them). Launched with
  {"only_waves": true, "last_wave": "3"}: it STOPS after wave 3, the checkpoint (reference test Q1 to Q6 on eyes
  6001 to 6003). To go on after the checkpoint is read: Workflow({scriptPath: that file, resumeFromRunId:
  "wf_1c3bab99-32e", args: {}}) replays waves 1a to 3 from the journal (same prompts) and runs waves 4, 5,
  Document, Review, Fix, check. Fallback: args {"first_wave": "4", "history": [...]} as a new run.
  Waves: 1a [a0] -> 1b [a, b, c, d] -> 2 [e, f, g, l, c2] -> 3 [h1, h2] -> 4 [k, m, i] -> 5 [j].
  Integration branch wip/capillary-port in $N/wt/port_base (from 3cbe420); package worktrees $N/wt/port_<key>
  on branches wip/port-<key>; each wave's integrator creates the next wave's worktrees.
  Dry run of the script with stand-in agents: $N/port_launch/dry_run.js (node dry_run.js '<args json>').
- Disk: three throwaway virtual environments of finished reviews deleted (fix_check/repair/venv,
  review_capillaries/maintainer/venv312 and venv313; 1.8 GB).

## Added 00:56 UTC, 4 Dec

- **E28, the bounded variant of the engine's closing stage (task #44): RUNNING.** Run wf_45a14e03-4fa, task
  wt221sxp2, launched 00:55; script $N/octa/tools/wf/engine-bounded-stage.js (copy of the persisted one), args
  {scratch}. One builder (folder $N/octa/macula/bounded/build: the rule, variants U, S, B-, B0, S0 and perhaps B*,
  shaped on eyes 6001 to 6008, judged once on 2001 to 2012, 101 to 108, 0 and 7), then two independent checkers
  side by side (verify_counts with six fresh eyes 3001 to 3006; verify_look with sheets, the report on seeds 101
  to 108 and the harness at OCTA scale). Nothing of it goes into the package. Notes to it:
  $N/octa/macula/bounded/NOTE_FROM_THE_COORDINATOR_<HHMM>.md.
- **E23 (instrument forms on real layouts): WORKFLOW COMPLETE** (wf_9415422f-a0b, task wm14tjki3, 00:55).
  forms:verify (independent; $N/octa/forms/verify/verify_answer.md): D17 against I1 not decided; the law I2 rests
  on the raw volume alone (pictures do not choose it: on the check parts the log-normal fit has the lowest cost);
  no number of an AngioVue or Triton preset changes; 11 of 18 lines for the specification stand, 5 narrower, 2
  fall (its section 4 has the wording). forms:content ($N/octa/forms/content/content_answer.md; UNCHECKED):
  pictures do not decide the length in a real superficial slab; tracings (26.9 mm/mm2, 25.4 merged at 30 um) and
  the pattern (39.8 projected, 28.1 merged) measure different things; proposed checkable target: centre lines of
  everything in the slab merged at 30 um hold 24 to 28 mm/mm2 at 0.5 to 1.4 mm; eye 6001 (48 in the slab) is over
  under either floor; floor and density must be set together.
  NEXT: one amendment round of the instrument specification when E24's check is in (E23 section 4 wording, E22's
  law, E19/E24 label rule), then instrument packages 6 to 11 after E18's check.
- Check-in re-armed for 01:21 UTC (trigger [identifier left out]).

## Added 01:08 UTC, 4 Dec: THE MACHINE WAS RESTARTED AT 00:58 UTC; every workflow and the training queue were cut and are running again

Nothing on disk was lost. Finished stages came from the journals (checked: each run started exactly its
interrupted agent again, with the key it had). NEW TASK IDS (the run ids are the old ones):
- E29 the port: wf_1c3bab99-32e, task wnuc177tj; scriptPath octa/tools/wf/capillary-port.js, args
  {"only_waves": true, "last_wave": "3"}; build:a0 began again at 01:00 (its worktree was still clean).
- E28 bounded closing stage: wf_45a14e03-4fa, task wz77742yh; scriptPath = the persisted script (copy:
  octa/tools/wf/engine-bounded-stage.js), args {scratch}; note octa/macula/bounded/NOTE_FROM_THE_COORDINATOR_0100.md.
- E25 nerve-fibre bed, judge: wf_e27c6125-e51, task w20rpligs; scriptPath octa/tools/wf/resume-round3-nfl.js
  (round3-nfl.js with the launch's args written in by embed_args.py; no args to pass).
- E24 grader, verify: wf_7d3fa587-615, task wkvqpmmg4; scriptPath octa/tools/wf/resume-grader-model.js. ITS TRAINING
  QUEUE was cut in its 26th training and started again by me at 00:59 (setsid, pid 287,
  octa/grader/runs/logs/queue.log): 25 of 30 records were there; the last five follow (about 3.5 min each).
- E18 instrument core, last check: wf_d34bafe0-5de, task wp0j6no2h; scriptPath
  octa/tools/wf/resume-instrument-core.js (build-packages.js with the args of args/call_20261203T132253 written in).
- Notes on the restart for the judge and the grader's checker: NOTE_FROM_THE_COORDINATOR_0101.md in
  octa/round3/nfl, octa/round3/nfl/judge, octa/grader, octa/grader/verify.
- THE PROTOTYPES COPY. The first checker of the mends (wf_728e2ed3-e76) had said NO GO for one sentence of LEFT_OUT.md
  and named six small points; its whole result: backup/private/mends_check_results/. The second checker was cut by the
  restart after 62 minutes without a result. I then applied the second round of mends (backup/mend_final_2.py, NOT
  published; five of the six small points, the sentence, README wrapped again; the tree before it:
  backup/private/final_before_mends_2; tried first on backup/private/trial_mend2, identical result; my rescan of the
  nine changed files: clean) and launched the LAST CHECK on the tree as it is: wf_3adb0c27-666, task wf3edriuu
  (script copy backup/mends_check_2_workflow.js; two checkers: mends2:second-round-changes and
  mends2:readme-true-and-nothing-left, the second takes over the folder of the cut one). On 'go' from both: push.
- DISK: 8.5 GB free at 01:07, so the raw and unpacked files of WOIVES and OCTA-CVD were deleted (5 GB; public,
  sources and checksums in the checked inventory; note octa/data/_logs/deleted_for_disk_space_*.md): 14 GB free.
- To resume any workflow script WITH LARGE ARGS exactly: octa/tools/wf/embed_args.py SCRIPT ARGS_JSON OUT writes a
  copy with the args written in; then Workflow({scriptPath: OUT, resumeFromRunId}).

## Added 01:23 UTC, 4 Dec

- **E24's queue of trainings ENDED at 01:20: 30 of 30 records.** One reading failed (logs/post__rescore_g1.log,
  01:19:47): in out/tables.md the two deep variants of block C have 0.000 'at the graders' fraction' (a failed
  reading, not a result). Note for the checker: octa/grader/verify/NOTE_FROM_THE_COORDINATOR_0122.md. grader:verify
  still running (task wkvqpmmg4).
- **E27, the few-label test (task #41): RUNNING.** Run wf_cba49440-91f, task w9khwcjxc, launched at 01:22 or 01:23 (its note says 01:24, a guess); scriptPath
  octa/tools/wf/few-labels-dev.js; args saved in args/call_20261204T0124_few-labels-dev.json (recovered from the
  first prompt of the transcript; for an exact resume use embed_args.py with that file). Sets: OCTA-500
  g1lumen_units_inner, g1_units_inner; Giarratano g1_units_svc, g1_sprouts_svc; ROSE-1 superficial g1s_units_svc,
  r2_units_all_svc; ROSE-1 deep g1_units_dvc, g1old_units_dvc. Stages few:build (addendum fixed before any run,
  planted tests) -> few:runs (its own queue, about three hours; folder octa/eval/few_dev) -> few:verify. Notes to
  it: octa/eval/few_dev/NOTE_FROM_THE_COORDINATOR_<HHMM>.md. IF THE MACHINE RESTARTS: its queue dies with it; the
  runs stage starts it again from its records.
- At 01:21: all six other runs were at work (port build:a0; E28 bounded:build; E25 judge; E24 verify; E18 check;
  the last check of the prototypes copy, both checkers). Disk 13 GB free, memory 14.8 GB available, no
  out-of-memory kill since the restart.

## Added 01:36 UTC, 4 Dec

- **E24 (grader model): WORKFLOW COMPLETE** (wf_7d3fa587-615; the check returned 01:33; octa/grader/verify/verify_answer.md).
  Stands: on OCTA-500 the lumen form of large2 is the best label (0.878 to 0.880 with no real label; +4 over the
  picture form at equal amount, 150 of 150 eyes); ROSE-1 superficial: no picture-read label beats the old label at a
  threshold set by a real number; Giarratano +1.0 / +2.3 in the row; deep not settled (two networks with an output
  ceiling; cells of 0.000 are a failed reading). Does not stand: 'the hypothesis does not hold': a label that is a
  function of the picture is a filter and the network learns the filter; the hypothesis needs labels DRAWN FROM THE
  TRUTH with the graders' choice (planned as E30; its trainings would have to wait for E27's queue). Note to E27:
  octa/eval/few_dev/NOTE_FROM_THE_COORDINATOR_0133.md. Task #35 done.
- **E31, instrument specification version 3: RUNNING.** Run wf_ac36d801-146, task wtq92ffl7, launched at 01:35 or 01:36 (its note to the agents says 01:40, which was my guess and is wrong);
  script octa/tools/wf/instrument-spec-v3.js (copy of the persisted one), args in
  args/call_20261204T0138_instrument-spec-v3.json (recovered from the first prompt; exact resume through
  embed_args.py). Writer -> two reviewers (against the evidence; as a builder) -> fixer. Output:
  octa/design/instrument_v3/ (instrument_spec_v3.md, changes.md, not_taken.md, findings.md). Notes to it:
  octa/design/instrument_v3/NOTE_FROM_THE_COORDINATOR_<HHMM>.md; WHEN E18's CHECK RETURNS, write its findings to
  octa/design/instrument_v3/LAST_CHECK_RESULT.md (the writer was told to look for that file).
  THEN: instrument packages ('the core amended', 6, 7, 8, 10) with build-packages.js on wip/octa-instrument.

## Added 01:49 UTC, 4 Dec: the prototypes copy, third round

- The last check (wf_3adb0c27-666) returned 01:41: BOTH checkers 'no go'. (1) second-round-changes: everything exact
  but one half-sentence that I had added to the README (it said six points were put right; five were). (2)
  readme-true-and-nothing-left: ONE REAL FIND: octa/continuity/verify/out/repro_table.md held five rows with numbers
  of single pictures of ROSE-1 (missed by three earlier lenses, which looked for ten or more records); plus seven
  smaller points. Results: backup/private/mends_check_results/mends2_*.json.
- THIRD ROUND applied 01:46 with backup/mend_final_4.py (NOT published; tried on backup/private/trial_mend4, identical;
  tree before it: backup/private/final_before_mends_3): the five rows cut and marked; three places of the checked
  inventory; a reading of licences 'for the project' out of three research files; one sentence of few-labels-dev.js
  IN THE COPY ONLY (the live script octa/tools/wf/few-labels-dev.js is unchanged: E27 runs from it); one sentence
  of build_sources.py; THE PACKAGE DIFF made again WITHOUT its changes to CLAUDE.md and docs/validation.md ([Left out of this copy: a passage written for the owner of the project.]); README, LEFT_OUT.md, list of mends,
  manifest. mend_final_3.py was superseded and never run on the tree.
- Then I added a README paragraph (who wrote the texts: AI agents; 'he' of a colleague means no person), because my
  rescan showed gendered pronouns for REAL PEOPLE in the notes (authors named by surname, raters of data sets):
  961 places in all, most for agents. PRONOUN PASS + FINAL CHECK: workflow wf_c958a59e-48c, task weged6edq (script
  copy backup/final_check_3_workflow.js): pronouns:mend (private script backup/private/pronouns/mend_pronouns.py)
  -> final-check-3 (folder backup/final_check_3). On 'go': push. If it names a blocking problem: mend, look, and
  push only when the mend is a text that the checker gave word for word; otherwise one more check of that mend.

## Added 02:24 UTC, 4 Dec

- **E18 instrument core: WORKFLOW COMPLETE** (wf_d34bafe0-5de; last check returned 02:23): 'ready with small fixes'
  on wip/octa-instrument at f929a9f (2,210 tests pass; no existing output changed; trial merge into 3cbe420 conflicts
  in seven files and fails one test pattern). The check's findings and my decisions on them are in
  octa/design/instrument_v3/LAST_CHECK_RESULT.md (the writer of E31 was told to read it): the seven small fixes go into
  the work package 'the core amended'; the word list of forbidden names leaves the repository; THE MERGE WAITS for
  that package. [Left out of this copy: a passage written for the owner of the project.]
- **E29 the port:** wave 1a merged 02:08 (5ac99db on wip/capillary-port; condition holds; substitution of hashing by
  tissue byte for byte on four networks). Wave 1b [a, b, c, d] building since about 02:13. Decision on the two noises
  of the waviness: octa/design/v3/NOTE_FROM_THE_COORDINATOR_0220.md (the table of 6.1 holds).
- **Prototypes copy:** pronouns:mend done 02:09 (218 places for real people in 65 files); final-check-3 running.
- Pictures sent to the owner: 01:51 (chart of the 30 grader trainings), 02:20 (E28 sheet of eye 2001).
- Check-in armed for 02:49 (trigger [identifier left out]).

## Added 02:33 UTC, 4 Dec

- **E32 the nerve-fibre bed mended: LAUNCHED about 02:31** (the clock was not read at the launch; this line was
  written at 02:33). Run wf_5466f535-ea5, task wzjrm2nsz. Script copy: octa/tools/wf/round3-nfl-mend.js; args:
  octa/tools/wf/args/call_20261204T0230_round3-nfl-mend.json (a script with args.scratch and args.notes: after a
  restart resume with Workflow({scriptPath, resumeFromRunId: 'wf_5466f535-ea5', args: <that file's args>})).
  Stages: mend:nerve-fibre-bed (folder octa/round3/nfl2/build) -> judge:mended-nerve-fibre-bed (octa/round3/nfl2/judge).
  It starts from E25's judgement (octa/round3/nfl/judge/report.md: fit for macular fields, not at the nerve head) and
  works its eight faults. Notes for it go to octa/round3/nfl2/NOTE_FROM_THE_COORDINATOR_<time>.md.
  THEN: plug the result in behind NerveFibreRequest after the port's checkpoint (a work package of its own).
- State at 02:33: prototypes final-check-3 running; port wave 1b (build:a, build:b running; c, d queued); E28
  bounded:build running; E27 few:build DONE, few:runs running; E31 writer running.
- 02:37: picture sent to the owner at about 02:37: updates/bounded_lines_0240.png (drawn 02:36; the name says 0240
  because I named it before I read the clock), a chart of E28's first counts (builder's own, unchecked), drawn by
  updates/bounded_lines_chart.py. Log 'Last update' written 02:37. E27's queue started 02:32:25 (196 jobs; 11 done by
  02:37, so about 80 minutes). Experiment log: row E32 added.

## Added 02:39 UTC, 4 Dec: the prototypes copy, one more small mend PREPARED (not applied)

- My own rescan of backup/final (private and secret patterns) found nothing private, and ONE thing against a rule
  of mine: five scripts of octa/tools/wf (build-packages.js, its copy and two more under before_restart_1317/ and
  from_session/) quote the line 'Co-Authored-By: ...' for commit messages, which NAMES A MODEL (no model identifier
  goes into a file that is pushed; commit messages themselves carry the line by the harness's rule). The session
  link in the next line of those scripts stays: it is in every public commit message of the development branch.
- backup/mend_final_5.py (NOT published; tried on backup/private/trial_mend5: exactly the five scripts, MANIFEST.tsv,
  staging/mended_after_the_last_check.tsv (101 -> 106 rows) and README.md (one paragraph of two lines added after
  the paragraph that ends 'checksums.') differ; no file of the trial holds a model name; the manifest holds against
  the tree). NOT APPLIED to backup/final while final-check-3 (wf_c958a59e-48c) reads the tree.
- ORDER when the check returns: save its result; work its findings; apply mend_final_5.py; then ONE short independent
  check of everything changed after the tree that final-check-3 read (the five scripts, the lists, the README);
  then push. Commit message for the branch: backup/private/prototypes_commit_message.txt.

## Added 02:45 UTC, 4 Dec: the prototypes copy, final-check-3 and what I did with it

- final-check-3 (wf_c958a59e-48c) returned 02:40: 'NO GO, for one thing only': the key as_mo_2016_with_[a pronoun]_lumens
  ('his' is an author of a paper) in three scripts of octa/design/judging_instrument and in the diff of the package
  branch. Everything else holds (76 changed files all accounted for, 218 pronoun changes all read, the README true,
  manifest and lists agree, private patterns 0 hits). Not blocking: risk R13 in four specification files names the
  licence matter in one line; the README does not mention the pronoun pass or the old checksum lines. Results:
  backup/private/mends_check_results/final3_*.json.
- WHAT I DID (02:41 to 02:45):
  1. Package branch: new branch wip/octa-instrument-archive = 9906f30 + commit 86affe8 (worktree wt/octa_archive),
     which renames the key to as_mo_2016_with_mo_lumens in vnv/octa_measures.py (two places) and
     tests/test_vnv_octa_measures.py; 49 tests of that file pass. Cherry-picked onto wip/octa-instrument as 7315828
     (tip was f929a9f); note for E31: octa/design/instrument_v3/NOTE_FROM_THE_COORDINATOR_*.md.
  2. New diff and commit list from 86affe8 (backup/private/new_diff/): the old diff and list are reproduced byte
     for byte by the same commands from 9906f30; new against old differ in five lines; applies on an export of 19c8f28.
  3. backup/mend_final_5.py (the model line in five scripts) and backup/mend_final_6.py (the checker's nine
     replacements in three scripts; the diff and list replaced; R13 out of four files by the checker's text; README
     four places; LEFT_OUT.md one; list of mends 101 -> 108 rows; manifest) tried on backup/private/trial_mend6 and
     APPLIED 02:44:52. The tree as final-check-3 read it: backup/private/final_before_mends_5.
- DELTA CHECK launched 02:45: wf_d12eee28-90f, task wv525hk4z (script backup/delta_check_workflow.js; one agent; its
  folder backup/delta_check; args in the launch, saved as backup/private/delta_check_args.json). On 'go': PUSH
  (rsync backup/final/ into wt/prototypes_branch keeping .git; commit with backup/private/prototypes_commit_message.txt;
  git push -u origin claude/octa-prototypes; verify). On a blocking finding with a text given word for word: apply,
  look, push. Otherwise mend and check that mend again.

## Added 02:50 UTC, 4 Dec: check-in

- Machine at 02:49: load 1.1, 14.9 GB memory available, 13 GB disk free, 0 out-of-memory kills since the restart.
- Runs at 02:49: delta-check running; port build:a and build:b running (c, d queued); E28 bounded:build DONE, its
  two checkers (verify-counts, verify-look) running; E27 few:runs 35 of 196 jobs; E31 writer running; E32
  mend:nerve-fibre-bed running.
- The worktree wt/prototypes_branch is FILLED AND STAGED with backup/final as mended at 02:44:52 (8,027 files, all
  mode 100644, nothing committed, nothing ignored). There is no rsync on this machine: backup/private/fill_worktree.sh
  FINAL WORKTREE empties the worktree but for .git and copies the tree in.
- Check-in re-armed for 03:18 (trigger [identifier left out]).
- E28's builder (answer octa/macula/bounded/build/bounded_answer.md, 2,150 lines; unchecked): the studied stage S
  should not go into the engine (its faults hold on 22 fresh eyes); the strict bound (B-, B0) is safe and gains
  almost nothing; B* (slack 0.3) gets half of S's fall of the rows on the 1.2 mm circle and none of the spokes; the
  sunburst of photographed vessels (24 supplying vessels into the 3 mm field where 14 to 18 are described) is the
  development's. NEXT after the two checks: decide; think about E33, an experiment on the development near the
  macula, outside the package.

## Added 02:51 UTC, 4 Dec: a plan for after E28's checks and E27's queue (NOT launched)

- What E21 (octa/macula/engine/engine_answer.md) and E28 say together: the sunburst near the macula comes from the
  foveal template of development and from a flow law without grip at the scale of the macula; every remedy that
  works (the studied stage S, a change of development) changes vessels that a photograph shows, and the remedy that
  keeps them (the strict bound) gains nothing. So the question is no longer 'which stage' but 'is the change worth
  eyes that differ from the ones the fundus panel judged'.
- E33, the experiment that ties this to the owner's purpose (pre-training): DOES THE SUNBURST MATTER FOR TRANSFER?
  Training sets from the same seeds, bed generator, renderer and labels on the trees of U (unchanged), S (studied
  stage) and B* (bounded with slack), the harness's U-Net trained on each (three seeds), scored without real labels
  on the real validation parts with E27's reading rule (floors set beforehand). If the variants do not differ, the
  engine stays as the panel judged it and the sunburst is documented as a known difference; if S or B* transfers
  better, there is a case for an option in the engine, and the tail faults of S decide which. Cost: bed and picture
  generation for about 40 eyes x 3 variants at nice 15, then one queue of trainings AFTER E27's queue has ended
  (never two trainings at once). Folder octa/macula/transfer_by_trees/. Write the workflow when E28's checks are in.

## Added 03:20 UTC, 4 Dec: THE PROTOTYPES BRANCH IS PUSHED

- Delta check (wf_d12eee28-90f) returned 03:18: GO, nothing blocking (result: backup/private/mends_check_results/
  delta_check.json). One loose wording of the README was put right by the text the checker gave (backup/mend_final_7.py,
  03:19: 'the name, 'the rater' or they now stands'; only README.md differs from the tree that the check read).
- PUSHED 03:20: branch claude/octa-prototypes, commit 4c42d7a118e2f8e87a37feec37724fcf34c55a78 (a root commit, no
  parents; 8,027 files). Verified through the API at 03:20: 8,027 blobs on the remote, the same paths, and every git
  blob id equals the local file (backup/private/remote_tree.json).
- The source of the branch stays backup/final; the worktree is wt/prototypes_branch. To refresh at a milestone: stage
  again with the same scripts and rules, check, fill the worktree (backup/private/fill_worktree.sh), commit on top.
- STILL TO DO after this entry: tell the owner; log D17 and 'Last update'; task #42; delete backup/final_before_mends,
  backup/stage2, the trial copies and wt/octa_archive.
- Check-in re-armed at 03:18 for 03:46 (trigger [identifier left out]).

## Added 03:22 UTC, 4 Dec: after the push

- DONE: log decision D17 rewritten (paragraph .169139, hash 1b80f103) and 'Last update' written 03:22 (paragraph
  .13388, hash a11a8b14); log row E28's result paragraph .200064 holds the builder's answer (unchecked); task #42
  completed; deleted backup/final_before_mends, backup/stage2 and the four trial copies; worktree wt/octa_archive
  removed (branch wip/octa-instrument-archive stays at 86affe8; wip/octa-instrument is at 7315828).
  KEPT: backup/final (the pushed tree), backup/private/final_before_mends_2, _3, _5 (the trees the checks read), the
  checkers' folders and all mend scripts (private, never published).
- Picture sent to the owner at 03:22: octa/macula/bounded/build/sheets/eye2004_within_3mm.png (five versions of the
  closing stage in one simulated eye; all simulated). Earlier: 02:37 the chart updates/bounded_lines_0240.png.
- STILL TO TELL THE OWNER in chat (done in the message that follows this entry): what the branch holds and does not,
  that it is public. [Left out of this copy: a passage written for the owner of the project.]

## Added 03:47 UTC, 4 Dec: check-in

- Machine at 03:46: load 4.3, 14.3 GB memory available, 13 GB disk free, 0 out-of-memory kills since the restart.
- Runs at 03:46: port build:a and build:b still running (transcripts written 03:44 and 03:46, so alive; port_a has
  commits, tip 7cb977e; port_b holds beds.py and tests uncommitted); E28 verify-look DONE 03:40, verify-counts
  running; E27 128 of 196 jobs; E31 both reviews done, fix:instrument-spec-v3 running; E32 mend running (alive).
- E28 verify-look (octa/macula/bounded/verify_look/verify_look.md; verdict 'fit with changes'): the builder's eyes and
  numbers reproduce (38 of 38 eye-variants to the last leaf); B- and B0 ARE the unchanged eye to the eye; S's faults
  hold on six fresh eyes; B* makes no eye strange and costs little at fundus scale (nothing beyond another hand of
  the labeller), BUT its gain at OCTA scale is half of what the builder said (bright lines on the 1.2 mm circle
  32.3 -> 28.5 on four fresh eyes, real 20.0 +- 4.1; one eye rises; the row hangs on an unfitted instrument number),
  spokes do not move, it opens bare areas in 5 of 12 eyes, and NO LOOK AT ANY SCALE finds a B* eye nearer a real
  macula. Its advice: nothing has to go into the engine now; before any use, a blind panel on OCTA pictures with the
  fitted instrument and one pre-training run on each variant. That is E33 as planned at 02:51.
- MY DECISION so far (final when verify-counts is in): no change of the engine; none of S, B-, B0, B* enters the
  package; trials go on with the patched copy outside it.
- Picture sent to the owner at 03:47: octa/macula/bounded/verify_look/sheets/octa_3001.png (simulated OCTA of eye 3001
  under U and B*; both simulated).
- Check-in re-armed at 03:46 for 04:14 (trigger [identifier left out]).

## Added 03:50 UTC, 4 Dec: E33 LAUNCHED

- **E33 does the sunburst matter for pre-training:** run wf_907dbd68-bca, task wea0t9aq6, launched at 03:50 (the clock was
  read for this line). Script octa/tools/wf/transfer-by-trees.js (a file: resume with Workflow({scriptPath,
  resumeFromRunId: 'wf_907dbd68-bca', args: <args of octa/tools/wf/args/call_20261204T0350_transfer-by-trees.json>})).
  Stages: trees:build (folder octa/macula/transfer_by_trees/build: addendum first, 24 eyes x U, S, B*, twelve sets,
  36 trainings in a queue that waits for every other queue, tables) -> trees:verify (.../verify). Notes for it go to
  octa/macula/transfer_by_trees/NOTE_FROM_THE_COORDINATOR_<time>.md. Task #47. Dry run of the script:
  port_launch/dry_run_generic.js SCRIPT ARGS_JSON (stub agents; two calls, no 'undefined' in a prompt).
- Launched BEFORE E28's verify-counts returned (note 4 of the args tells the builder what to do if that check finds
  a variant faulty), because building the sets takes two to three hours of processor time and its trainings can only
  start after E27's queue.

## Added 03:55 UTC, 4 Dec: E28 COMPLETE

- **E28 workflow complete** (wf_45a14e03-4fa; verify-counts returned 03:53; verify-look 03:40). Both: 'fit with
  changes' as an option that is off; neither finds that it is worth having. Reports: octa/macula/bounded/build/
  bounded_answer.md, verify_counts/verify_counts.md, verify_look/verify_look.md. Logged: row E28 (status .198540
  'Done ... (D18)'; new paragraph .230716 with the checks), decision D18 (row .232771 of table .7011): NO CHANGE OF
  THE ENGINE NOW, no stage enters the package even as an option; the sunburst goes into docs/model.md section 10 as a
  known difference when the OCTA work is documented (task #31). Task #44 completed.
- Note for E33's builder with the second check's findings: /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/NOTE_FROM_THE_COORDINATOR_0355.md

## Added 04:17 UTC, 4 Dec: check-in, and a decision for the port

- Machine at 04:14: load 3.6, 14.0 GB memory available, 13 GB disk free, 0 out-of-memory kills since the restart.
- Runs at 04:14: PORT build:a DONE (wip/port-a at 7cb977e) and build:b DONE (wip/port-b at ad29a2e; whole suite
  1598 passed, 20 skipped with an empty data directory), build:c and build:d started 04:14; E27 173 of 196; E31
  fixer running; E32 mend running; E33 trees:build running. Check-in re-armed at 04:14 for 04:42 (trigger
  [identifier left out]).
- **FINDING of port package A (unchecked by a second agent, but measured three ways):** the bed generator is not
  the same to the last digit on another numerical environment: the prototype AS IT IS without numpy's AVX-512 paths
  saves another network in 3 of 3 reference eyes (2 to 4 nodes more or fewer of about 140,000; 18 to 82 nodes moved
  by up to 0.03 mm); the C-library formula of 6.1 for a wave vector does the same. The specification's rule 3 of
  1.2 and test 48 supposed a chance of 1e-12 per choice.
- **MY DECISION (D19; written INTO the specification at the end of section 9.0 at 04:17, because port packages
  read 9.0 and look for no notes; the text before: octa/design/v3/capillaries_spec_v3_before_coordinator_insert_0417.md;
  note octa/design/v3/NOTE_FROM_THE_COORDINATOR_0417.md):** the port keeps the prototype's arithmetic; Q1 (bytes) is
  asked only in the reference environment (found by a probe), Q2 to Q6 everywhere with measured tolerances; test 48
  worded anew; no repository test may fail for want of AVX-512; documents promise the same bed on one machine and
  library only; no rule changes before the checkpoint; AFTER it a package of its own looks for the cheapest way to
  make a bed the same on every processor (deterministic elementary functions in the decision path), or shows there
  is none. Build:c and build:d started at 04:14, three minutes BEFORE the insert: check at integrate:1b whether they
  read it (C is the reference harness: if it did not, tell the integrator of the next wave by resume_notes).

## Added 04:20 UTC, 4 Dec: E27's first tables, a picture, the log

- E27 at 04:18: 181 of 196 jobs; Giarratano, OCTA-500 and ROSE-1 superficial complete for k = 1, 5, 20; ROSE-1 deep
  lacks k = 20. Interim tables: octa/eval/few_dev/results.md (written 04:10 from 166 records by its own code).
  MEANS (three draws; builder's, unchecked): zero labels: ours 0.843 / 0.874 / 0.673 (Giarratano g1_units_svc,
  OCTA-500 g1lumen_units_inner, ROSE-1 svc g1s_units_svc), Kreitner 0.823 / 0.787 / 0.668, null 0.826 / 0.604 / 0.499.
  k = 1: scratch 0.774 / 0.867 / 0.744; ours 0.832 / 0.892 / 0.725; Kreitner 0.817 / 0.885 / 0.743. k = 20: scratch
  0.884 / 0.895 / 0.762; ours 0.876 / 0.897 / 0.743; Kreitner 0.879 / 0.898 / 0.756.
  READ PLAINLY: a gain at very few labels on two tests, none at twenty, and on ROSE-1 superficial our start is BELOW
  from scratch at every k. Hypotheses to test after the check: (a) the simulated label rule for thick and thin
  vessels marks otherwise than ROSE's graders, and fine-tuning at the lower learning rate (0.0003 against 0.002 from
  scratch) does not undo it in 500 to 1,000 steps; (b) the small network (118,305 parameters) has little to gain
  from pre-training once twenty images are there. Both speak for E30 (labels drawn from the truth with the graders'
  choice) before more pictures.
- Picture sent to the owner at 04:20: updates/few_labels_first_0419.png (chart by updates/few_labels_chart.py RUNS OUT).
- Log: 'Last update' written 04:21 (paragraph .13388, hash a5804eb9); decision D19 is row .233995 of table .7011.

## Added 04:22 UTC, 4 Dec: E27b LAUNCHED

- What I read from E27's records at 04:22 (my own reading, unchecked): on ROSE-1 superficial at k = 20 the
  pre-trained runs END at a higher training loss than from scratch (0.52 to 0.56 against 0.51 to 0.53) and score
  lower on their own training images (0.764 to 0.784 against 0.781 to 0.788), in the order of their validation
  scores; EVERY pre-trained start, the null set included, is below scratch there, and at k = 20 on Giarratano too.
  The protocol continues a pre-trained network at a learning rate of 0.0003 and trains from scratch at 0.002 for the
  same steps: a handicap of the recipe may be part of 'pre-training does not help at twenty labels'.
- **E27b the few-label test without that handicap:** run wf_949a0f6a-3e4, task wm2oi03wv, launched 04:22. Script
  octa/tools/wf/few-labels-rate.js (a file; resume with Workflow({scriptPath, resumeFromRunId: 'wf_949a0f6a-3e4',
  args: <args of octa/tools/wf/args/call_20261204T0422_few-labels-rate.json>})). Stages rate:build (folder
  octa/eval/few_rate/build: diagnosis from E27's records, a second addendum fixed first, variants RATE and LONG with
  a control, queue that waits for every other queue, tables beside E27's) -> rate:verify. Notes for it go to
  octa/eval/few_rate/NOTE_FROM_THE_COORDINATOR_<time>.md. Task #48. E27's tables stand as they are; nothing is pooled.
- ORDER OF THE TRAINING QUEUES on the one machine: E27 (ends about 04:30) -> E27's verifier (a few cells) and E27b
  (about 90 minutes) -> E33 (36 trainings of 3 to 4 minutes, from about 06:00). Each waits while another process
  has PyTorch loaded.
- 04:23: experiment log: row E27b is .237322 (hypotheses cell .238622 'H16, H19'); two hypotheses added to table .1497:
  H18 (row .238627: the sunburst limits pre-training; tested by E33) and H19 (row .239669: 'no gain at twenty labels'
  is partly a handicap of the recipe; tested by E27b); E33's row .229267 and E28's row now point at H18. DO NOT GUESS
  hypothesis numbers: look them up (search the doc for the number, view the row).
- Running at 04:23 (seven agents): port build:c and build:d; E27 few:runs (then few:verify); E27b rate:build; E31 fixer;
  E32 mend; E33 trees:build.

## Added 04:39 UTC, 4 Dec: E31 COMPLETE, E34 LAUNCHED

- **E31 instrument specification v3: workflow complete** (wf_ac36d801-146; fixer returned 04:37). Final text:
  octa/design/instrument_v3/instrument_spec_v3.md, 5,470 lines (4,701 before the two reviews; the text as reviewed in
  before_reviews/); every finding of both reviews worked in (the record is the last part of changes.md); not_taken.md.
  25 decisions (D20 to D25 new: forms are words, labels are drawn from the truth, large vessels cut by lumen with a
  calibration after every renderer change, a training set has the slab of its test, the network is read as capillary
  specification 3 writes it, the built layout stands). Work packages: C, 6, 7a, 7b, 8a, 8b, 10, 11a now; 9 and 11b
  after the capillary port. 18 questions for the owner in its section 11. [Left out of this copy: a passage written for the owner of the project.]
- **E34 the instrument, second stage:** run wf_0f7ef822-0fd, task wqde000ek, launched 04:39. Script
  octa/tools/wf/instrument-stage2.js (build-packages.js with the args of
  octa/tools/wf/args/call_20261204T0440_build-packages_instrument_stage2.json embedded by embed_args.py; the file
  name says 0440, the launch was at 04:39; RESUME: Workflow({scriptPath: that script, resumeFromRunId:
  'wf_0f7ef822-0fd'}) with NO args). Branch wip/octa-instrument in wt/octa_base (tip 7315828 = 'against').
  Waves: c [c in wt/octa_c on wip/octa-c] -> integrate:c makes worktrees octa_6, octa_7a, octa_8a, octa_11a ->
  d [6, 7a, 8a, 11a] -> integrate:d makes octa_7b, octa_10 -> e [7b, 10] -> integrate:e makes octa_8b -> f [8b] ->
  document -> review:specification + review:maintainer -> fix -> check. Build-packages agents look for NO notes.
  NOT merged, NOT pushed: [Left out of this copy: a passage written for the owner of the project.] Task #49.
- E30 (labels drawn from the truth with the graders' choice) will use octa/labels.py of package 8a when wave d is
  integrated: its policies are data records.

## Added 04:44 UTC, 4 Dec: check-in; E27's fourth test corrects my first reading

- Machine at 04:42: load 3.1, 13.7 GB memory available, 12 GB disk free, 0 out-of-memory kills since the restart;
  one process reniced. Check-in re-armed at 04:42 for 05:10 (trigger [identifier left out]).
- Runs at 04:42: port build:c, build:d; E27 all 196 records, few:runs writing tables (few:verify next); E27b
  rate:build (diagnosis.md written 04:36); E32 mend; E33 trees:build (sets U, S, Bs in work); E34 build:c.
- **E27 complete as records (builder's tables in octa/eval/few_dev/results.md, written 04:42; UNCHECKED).** ROSE-1
  deep (cl-F1@3): scratch 0.512 / 0.443 / 0.428 at k = 1 / 5 / 20 (unstable: 0.345, 0.594, 0.344 at k = 20; ceilings
  marked), null 0.592 / 0.587 / 0.660, Kreitner 0.648 / 0.657 / 0.670, ours g1_units_dvc 0.612 / 0.658 / 0.695
  (zero labels 0.582). So my caption of 04:20 ('with twenty real images pre-training gives no gain on any test') was
  true of the three tests then complete and is NOT true of the fourth: corrected to the owner at 04:44 with the chart
  updates/few_labels_all_0443b.png (updates/few_labels_chart4.py RUNS OUT; four panels).
- E27b's diagnosis (octa/eval/few_rate/build/diagnosis.md; builder's, unchecked): the pattern 'higher end loss,
  lower score on the trained images, lower validation score than from scratch' holds in all four pre-trained starts
  on ROSE-1 superficial at k = 20 and in three at k = 5; on OCTA-500 and ROSE-1 deep it is the other way round
  (pre-trained runs end lower and score higher); the loss curve is empty in every record of the first test.
- 04:44: experiment log: 'Last update' written 04:45 (paragraph .13388, hash 46904a1c); a new section 'Questions for the
  owner, as of 4 Dec, 04:45 UTC' stands after the decisions table (heading .246102, list .246254, eight questions with
  what I do without an answer). Row E31 is 'Done'; row E34 is .240946. WARNING TO MYSELF: a search of the log for a
  common phrase returns whole cells (tens of thousands of characters): search for an id like 'E34' or a rare word.
- Picture sent to the owner at 04:44: updates/few_labels_all_0443b.png (four tests; corrects the caption of 04:20).

## Added 05:15 UTC, 4 Dec: check-in; an out-of-memory kill at 05:06

- Machine at 05:10: load 5.6, 13.1 GB memory available, 12 GB disk free; ONE out-of-memory kill since the restart
  (dmesg: 05:06:14, pid 19849 python, 12.3 GB resident). One process reniced.
- WHOSE: a mutation run of the port's package D (port_d_work/mutate.py, started 04:56:08 by build:d; pid 19806 was
  mutate.py and 19849 the pytest of one mutant of retina/wiring.py that allocated without end). No other job died:
  E32's, E33's and E27b's queues show no failed job at that time; the page cache was dropped and the load rose.
  The builder started mutate.py again at 05:12:57 from mutant 0 WITHOUT a memory guard: the same mutant may balloon
  again at about 05:20; the kernel kills the largest process, which is that mutant.
- I TRIED to start a detached watchdog that kills any process above 5 GB (octa/tools/wf/memory_watchdog.sh was not
  written): THE PERMISSION SYSTEM REFUSED IT as a destructive action. Not retried, not worked around. Told the
  owner. What I did instead: notes NOTE_FROM_THE_COORDINATOR_0515.md in octa/design/v3 (port builders read notes there
  when they start), octa/round3/nfl2, octa/macula/transfer_by_trees and octa/eval/few_rate: changed code runs under
  'ulimit -v 6000000; timeout 300'; any process stays under 2 GB.
- FOR MY OWN PROMPTS FROM NOW ON: add that rule to the machine rules of every workflow that tests mutants or builds
  large fields.
- Runs at 05:10: port build:c, build:d; E27 few:runs DONE, few:verify running; E27b rate:build, queue at 17 records;
  E32 mend (three for_the_owner sheets of the nerve head exist); E33 trees:build (four sheets exist; sets in work);
  E34 build:c.
- 05:15: check-in re-armed at 05:15 for 05:43 (trigger [identifier left out]). Picture sent to the owner at
  05:15: octa/macula/transfer_by_trees/build/sheets/octa500_3m.png (eight eyes, picture and large-vessel label under
  U, S and B*; simulated only). Log 'Last update' written 05:15 (paragraph .13388, hash 9e0f6df0). The owner was
  told in chat about the kill at 05:06 and the refused watchdog.
- 05:17:08: CORRECTED two times that I had written without reading the clock (the picture and the log update were at
  05:15, not 05:16 and 05:17). The log's question list has a ninth entry (paragraph .250526, added 05:17): the full
  release of OCTA-500 (IEEE DataPort login), for an artery-and-vein test and a depth test.
- 05:17:08: the runaway mutant of port_d_work/mutate.py is ballooning AGAIN (pid 24311, pytest of tests/test_retina_wiring.py,
  4.2 GB after 3.5 minutes): the kernel will kill it at about 12 GB. I do not kill it (the permission system
  refused a process killer). Expect dmesg to count 2 at the next check-in; check then that no other job died.

## Added 05:22 UTC, 4 Dec: E27 COMPLETE AND CHECKED

- **E27 workflow complete** (wf_cba49440-91f; few:verify returned 05:19). Report:
  octa/eval/few_dev/verify/few_verify.md. SOUND: no test part opened (code read, 17 planted attempts, a watch on four
  cells); every table again from the records; 8 of 180 trainings again to the last digit. NOT CLEAN, both disclosed:
  the renderer was fitted on the validation parts of ROSE-1 and Giarratano; starts and fine-tune rate chosen in
  view of validation parts. THE CHECK'S READING: usable for pre-training; NOT shown to be a better start than
  Kreitner's simulator; nothing at twenty labels on the mask tests; 'better use of labels' shown nowhere; what the
  project's sets have is the best score with NO label (OCTA-500 0.874 against 0.787). The deep result is a
  statement about scratch on sparse labels (random curves mend it as well).
- MY CAPTIONS of 04:20 and 04:44 read means; 'the best start on the deep labels at twenty images' is not a reading
  by the rule. Corrected in the log (row E27, status .203396, result .205060) and to the owner in chat.
- NEW FILE octa/eval/FOR_THE_FINAL_COMPARISON.md: the disclosures (the sheet with three ROSE-1 test images; numbers
  on all 39 scans; validation parts not clean for pictures; THE HARNESS'S check_protocol.py READS TEST IMAGES for
  descriptive statistics, run among others by the transfer stage on 3 Dec at 22:06:55; choices made in view of
  validation parts) and what the verifier asks of the final comparison. Add to it, do not rewrite it.
- PLAN (not launched; the machine's training queue is full until about 08:30: E27b, then E33): E35 'a larger
  network': the few-label test on two tests with a network ten times the size, pre-trained on the same sets, to see
  whether the small network hides what pre-training is worth. And an artery-and-vein test if the owner gets the full
  OCTA-500. Task #41 completed.

## Added 05:48 UTC, 4 Dec: check-in of 05:43; port packages C and D returned, integrate:1b running

- Machine at 05:46: load 3.3, 13.6 GB memory available, 12 GB disk free; dmesg counts 2 out-of-memory kills (05:06:14
  and 05:22:27, both a mutant of port_d_work/mutate.py; nothing since; no other job died). One renice pass at 05:43.
- Check-in re-armed at 05:44 for 06:12 (trigger [identifier left out]).
- **Port (wf_1c3bab99-32e): build:c and build:d DONE; integrate:1b RUNNING** (it reads octa/design/v3/NOTE_* when it
  starts, and the specification with my insert of 04:17 at the end of 9.0).
  - build:c: wip/port-c at 6545799. Test code only under tests/reference/ (sources, convert, compare, record_stages,
    checksums.json, params.json) and tests/test_reference_prototype.py (70 tests); reference data in
    /root/.cache/vivarium_eye_vessels/capillary_reference (62 files, 354 MB). Q1 written and passing here for eyes
    6001 to 6003. ITS NOTE FOR THE DOCUMENTS CALLS A DIFFERING NODE TABLE ON ANOTHER PROCESSOR 'AN EXPECTED FAILURE':
    THAT IS AGAINST MY DECISION D19 (no repository test fails for want of AVX-512; Q1 is asked only in the reference
    environment, found by a probe, and skipped elsewhere). CHECK integrate:1b's RESULT FOR THIS; if it did not take
    the decision in, a small package before wave 3 has to.
  - build:d: wip/port-d at fba5378. retina/wiring.py (EyePlan, eye_plan, DrawnRule, every_row) and
    tests/test_retina_wiring.py (76 tests; pass with the AVX-512 and AVX2 code paths off). With the prototype's draws
    fed in, the plan equals the prototype's on all 14 cached eyes bit for bit; the prototype run with this plan
    saves the networks of eyes 6001 to 6003 at 3 mm and of 6001 at 6 mm byte for byte. 64 mutants, all caught (two
    tests added). Seventeen departures, none of which changes a network; FOR THE SPECIFICATION (not amended yet):
    'every row after its parent' cannot be asked of a node table (about one row in four stands before its parent);
    'flow never above the parent's' holds to rounding only (1e-16 in one eye of four); test 34's cut is 15 um, not
    8; warp rounds nothing; a root without a child is no terminal. ONE POINT IT LEFT TO THE OWNER, WHICH I DECIDE
    AS COORDINATOR: the moves of the beginnings of collecting venules are summed in the order in which scipy's k-d
    tree lists its pairs (1 of 3,623 beginnings differs by 1.4e-17 mm with sorted pairs). KEPT as the prototype has
    it until the checkpoint, because the reference test asks for the prototype's bytes; it goes to the package on
    determinism between machines after the checkpoint (a scipy version could list the pairs otherwise).
  - TWO FACTS ABOUT THE NODE TABLE for CLAUDE.md when the port is documented (D's for_the_documents): its rows are
    not in the order of the trees; the flow of a row passes its parent's by a last digit in about one eye of four.
- E27b (wf_949a0f6a-3e4): rate:build; 109 record files under octa/eval/few_rate/build (4 in the last 12 minutes); a
  training runs at nice 5. The builder's note on one draw (unchecked): four times the steps lift every run by 1.3
  to 2.1 points, scratch included, and the saved networks at 0.0003 stay behind scratch at 0.002.
- E33 (wf_907dbd68-bca): trees:build; sets in work, no training record yet (its queue waits for E27b's).
- E34 (wf_0f7ef822-0fd): build:c; a pytest of tests/test_octa_*.py was running at nice 0 (its own test run).
- E32 (wf_5466f535-ea5): mend; the code is frozen a second time (04:57) and measured (log.md of nfl2/build, 05:41):
  0 blind ends, islands, vessels on no way, one-sided parts and self-crossings in all fourteen delivered networks;
  bed on the head 24.1 to 31.2 mm/mm2 (rule 29.6 to 35.2); slow share 0.106 +- 0.027; the tracer's free ends stay
  where the first rebuild put them (7.48 per mm; first rebuild 7.36; round 1's bed 8.23). An island of the
  SUPERFICIAL bed in eye 6701 (not of this bed; a probe runs).
- Pictures sent to the owner at 05:48: nfl2/build/sheets/for_the_owner_nerve_head_eye6001_after_the_first_rebuild.png
  and ..._now.png (drawn networks, simulated only), with the builder's own remark that the straight ties give the
  head away and that the judge has not looked.
- 05:50: experiment log 'Last update' written 05:49 (paragraph .13388, hash 8b777d43). SPECIFICATION AMENDED AGAIN:
  entries 3 and 4 at the end of 9.0 of octa/design/v3/capillaries_spec_v3.md (written 05:50; the text before is
  capillaries_spec_v3_before_coordinator_insert_0550.md): D's findings as decisions (rows not in tree order; bounds
  to rounding; cut of test 34 at 15 um; warp rounds nothing; terminal; order of pairs kept; EyePlan as built) and
  'Q1 is skipped outside the reference environment, never fails'. Note for later builders:
  octa/design/v3/NOTE_FROM_THE_COORDINATOR_0550.md. I CHECKED three of D's facts myself on coarse eyes 11 to 18
  (coordinator_checks/node_table_facts.py): 20 % of rows before their parent; flow above the parent's by 1.3e-16
  in 2 of 8 eyes; thinnest lumen 7.8 to 9.4 um.
- 05:55: READ the merged reference test (wt/port_base at 20d3d3b): differences in last digits end in pytest.xfail (no failure), but a node table with a row more or less on another processor FAILS an assert before that. Added to octa/design/v3/NOTE_FROM_THE_COORDINATOR_0550.md for work package C2 (wave 2). Chart script for E27b ready: updates/few_rate_chart.py RUNS OUT 20 FIRST_TEST_RUNS (partial chart updates/few_rate_partial.png, not sent).

## Added 06:14 UTC, 4 Dec: check-in of 06:12; A THIRD out-of-memory kill (the instrument's builder); E32's mend returned

- Machine at 06:12: load 3.1, 14.0 GB memory available, 11.1 GB disk free; dmesg counts THREE kills. One renice.
- THE THIRD KILL: 05:49:57, pid 2025 python, 13.1 GB. WHOSE: E34's build:c (agent ad0eb24eaaf37a805). At 05:49:46 it
  probed its own code with a value far outside its range: presets.plateau_gain with speckle_depth_um=1e9, without
  a memory limit ('Exit code 137 ... Killed' in its transcript). It then added a cap (_MOST_SPECKLE_DEPTH_UM in
  octa/presets.py) so that such a value is refused. NO OTHER JOB DIED: E27b's queue has exit 0 in every job
  (48 done at 06:12); the port integrator's test run went on; E32 and E33 had no job at that moment.
- WHAT I DID: E34's agents read no notes, but they read the specification. Inserted at the start of 10.2 of
  octa/design/instrument_v3/instrument_spec_v3.md (06:14; the text before:
  instrument_spec_v3_before_coordinator_insert_0614.md): 'A rule of the machine': mutants, probes with values
  outside a range and scenes of 6 mm or more run under ulimit -v 6000000 and timeout 300, one at a time, under
  2 GB; a value with which the instrument takes memory without bound is a defect, refused with a ValueError and
  held by a test. Kill nothing by hand; no watchdog (refused).
- **E32 (wf_5466f535-ea5): mend:nerve-fibre-bed DONE, judge:mended-nerve-fibre-bed RUNNING.** The builder's tally
  (unchecked): of the last judge's eight faults 4 closed (1 for the bed, 2, 6 for the other beds, 8), 1 better
  (3), 3 open (4: no picture row nearer to real; 5: the still share 0.106 +- 0.027; 7: the amount depends on the
  drawn table and the layer model). Nothing of the bed is removed after it is made (a piece is made only on an
  'ear': a way of at most 0.45 mm between two feet). 0 blind ends, islands, vessels on no way in 31 of 32
  fields; bed on the head 0.81 to 0.89 of the rule; 6.5 to 9.2 % of it not made (first rebuild 41 to 54 %).
  THE TIES GIVE THE HEAD AWAY (461 to 572 straight twigs per head; a tie goes to the nearest end of any drawn
  piece, a trunk included; no pathway is read). NOT BUILT: the mapping onto NerveFibreRequest/NerveFibreBed;
  spec_3_6_amended.md section 4 lists five things the request of version 3 lacks (per piece of the superficial
  bed whether it lies on a way after the removal; where the nodes of other beds are written; the lumens of the
  superficial bed and of vessels between beds; per drawn node whether the vessel ends there; drawn pieces 0.40 mm
  beyond the built box where a field holds the nerve head) AND THAT THE BED HAS TO RUN AFTER THE REMOVAL OF DEAD
  BRANCHES, where specification 3.0 calls a generator at step 8, before it. Design:
  octa/round3/nfl2/build/design.md; amended rule: build/spec_3_6_amended.md; 14 networks in build/networks.
- A DEFECT OF THE PATTERN ITSELF that the mend's builder confirmed (the second judge had found it): an ISLAND OF
  THE SUPERFICIAL BED in the 6 mm field of eye 6701 (15 vessels, 1.535 mm), there without the nerve-fibre bed
  too. The port carries the pattern over byte for byte, so it carries this. FOR AFTER THE CHECKPOINT: a rule that
  takes out what hangs on no artery and no vein, with a test on that field.
- Port: integrate:1b still running (its first test run of the new files passed 94 % at 05:51 and it started the
  engine, network and dataset files at 05:52). E27b: 48 jobs done, long block running (about 200 s a job).
  E33: sets built twice byte for byte; its 36 trainings wait. E34: build:c.
- Picture sent to the owner at 06:14: nfl2/build/sheets/for_the_owner_superficial_triton_3mm_eyes_6001_to_6004_whole.png
  (simulated pictures only).
- 06:16: experiment log updated at 06:15: 'Last update' paragraph .13388 hash 2821a30d; row E32 status paragraph
  .220663 (hash 466700c6) 'built; its judge is running', result paragraph .221778 (hash 901349af) with the
  builder's tally; NEW DECISION ROW D20 (.256815): the node table as it is, bounds to rounding, the reference test
  skipped on another processor. Check-in re-armed at 06:15 for 06:43 (trigger [identifier left out]).
- 06:16: note for G and H2 added to octa/design/v3/NOTE_FROM_THE_COORDINATOR_0550.md: the request will grow (five things of E32's builder), the later bed is called after the removal, before/after may be -1; build so that these can be added, add none now.

## Added 06:46 UTC, 4 Dec: check-in of 06:43; the port's wave 1b merged, wave 2 running; E27b's trainings done

- Machine at 06:43: load 2.8, 14.0 GB memory available, 10.9 GB disk free; dmesg still counts THREE kills.
- **Port (wf_1c3bab99-32e): integrate:1b DONE; wave 2 RUNNING (build:e, build:f; then g, l, c2).** The integrated
  branch: wip/capillary-port at 75afa43 (four merges A, B, C, D and two commits of the integrator: fee190b 'Hold
  the grower of the beds to the networks of its prototype', 75afa43 'Tie the plan of an eye to the format, and
  name the modules of the beds'). THE CRITERION OF THE WAVE HOLDS: the eight files that hold it, 1,000 passed;
  tests 1 to 20, 24, 28, 29, the plan halves of 30 and 34, 35, 62; the substitution run of B is now a test of the
  repository (two runs: seven functions on eyes 6001 to 6003, chains with faces on 6001), bit for bit.
  DECISION D19 TAKEN IN: sources.environment() and in_reference_environment() (the wave vectors of the stream
  axis of eye 6001 against a recorded SHA-256); with the AVX-512 paths off 1,137 passed, 11 skipped, NONE FAILED
  (also with AVX2 off). Q1 asserts development everywhere and is skipped outside the reference environment.
  The whole suite collects 1,828 tests and was NOT run whole (508 tests in nine files that import nothing of
  the wave). Evidence in scratch folder port_wave1/. Worktrees of wave 2: wt/port_e, port_f, port_g, port_l,
  port_c2 (branches wip/port-e ...), each at 75afa43.
- WHAT THE WAVE PASSED ON, DECIDED BY ME at 06:44 (entry 5 at the end of 9.0 of
  octa/design/v3/capillaries_spec_v3.md; the text before: capillaries_spec_v3_before_coordinator_insert_0644.md;
  note for G, L, C2 and the integrator: octa/design/v3/NOTE_FROM_THE_COORDINATOR_0644.md): nfl_wave is
  tissue.waves WITH component 0; a1 of step 9g is an argument, GROW_NAMES keeps 52 names (E started before this:
  the integrator of wave 2 takes it out again if E added it); moved_by_vessels: the format stays, H2 holds None
  by a test; the ten rows of TARGETS are L's; B's substitution is two runs; life of the deep bed stays one pair.
  FOR THE REVIEW OF THE PORT: the regression's weights (6.3 item 5 against 3.1 step 9c), the border of the
  occupancy, where the reference lives for good, about 110 of 164 parameters of params.json held by no test.
- **E27b (wf_949a0f6a-3e4): rate:build DONE (80 trainings 04:53 to 06:33, none failed), rate:verify RUNNING.**
  Builder's reading (octa/eval/few_rate/build/answer.md, results.md): at k = 20 with the pre-trained starts at
  0.002 no start reads against scratch (ROSE-1 superficial +0.002, +0.004, -0.001, +0.002; first test -0.012,
  -0.006, -0.018, -0.008; Giarratano 0.000, -0.001, -0.004, -0.002); LONG: scratch +0.014, starts still 0.005 to
  0.011 below; SLOW control -0.0098 on both tests (0.0002 under the floor: by the letter 'the handicap was real'
  is not said); k = 1 on Giarratano: the slow rate protects the start (+5.8, +5.9 at 0.0003; +1.8, +1.1 at 0.002).
  NOT RUN: OCTA-500, ROSE-1 deep, k = 5. Its proposals for the final comparison (add to
  octa/eval/FOR_THE_FINAL_COMPARISON.md AFTER the check): no difference to scratch at k = 20 read from an arm
  trained at 0.0003; a pre-trained arm at the scratch rate beside it, or a rate per k fixed on training-side
  data. Chart sent to the owner at 06:45: updates/few_rate_all_0645.png (script updates/few_rate_chart.py).
- **E34 (wf_0f7ef822-0fd): build:c DONE (wip/octa-c at cbf4ab1; 1,026 tests of eight files pass; the forms of a
  preset: look_law, speckle_pairs, looks_rule, tail_by_calibre_um, scale_per_um; NOT_CLAIMED; digest;
  plateau_gain refuses more than 500 um), integrate:c RUNNING.** Its builder wrote three measured quotients into
  3.7 and 9.3 of the instrument specification, as its entry asks. A LEFTOVER it names: the instrument branch's
  retina/layers.py (lines 196, 197) still has a sentence with 'his' for an author; the development branch and
  the port's branch do not (checked 06:45): AFTER THE MERGE of the instrument, search again.
- **E33 (wf_907dbd68-bca): its queue started at 06:45:30** (planted tests and the harness check on the twelve
  sets hold); 36 trainings, to end near 09:30.
- E32: judge running.
- Experiment log at 06:46: 'Last update' paragraph .13388 hash 198f3347; row E27b status paragraph .237330
  (hash 234e3d13), result paragraph .238594 (hash 8a78699a); H19 status paragraph .240044 (hash e0237fe3).
- 06:47: check-in re-armed at 06:47 for 07:14 (trigger [identifier left out]).
- 06:48: A PICTURE IS READY for the check-in of 07:14 (looked at; not sent): updates/package_bed.png, drawn by
  updates/draw_package_bed.py with PYTHONPATH=wt/port_base/src:wt/port_base/tests: the bed that the package's own
  grower (retina/beds.py at 75afa43) makes on the 3.2 mm box of its tests (bare tissue, rules of the superficial
  bed, as grown: 29,254 nodes, 31,670 pieces, 34.6 mm/mm2). To know when drawing again: A BOX OF THE PACKAGE IS
  x0, x1, y0, y1 (the prototype's was x0, y0, x1, y1); my first drawing had it wrong and was deleted.

## Added 07:15 UTC, 4 Dec: check-in of 07:14; nothing finished since 06:46

- Machine at 07:14: load 4.0, 14.2 GB memory available, 10.6 GB disk free; dmesg still counts THREE kills; no
  process needed a renice.
- Runs: port wave 2 (build:e, build:f running); E27b rate:verify running; E33 trees:build (queue: 14 jobs done,
  none failed); E34 integrate:c running; E32 judge running.
- Picture sent to the owner at 07:15: updates/package_bed.png (the bed of the package's grower on its test box).
- Experiment log: 'Last update' paragraph .13388 written 07:15, hash 6dd298db.
- Check-in re-armed at 07:15 for 07:43 (trigger [identifier left out]).

## Added 07:38 UTC, 4 Dec: E27b COMPLETE AND CHECKED ('the reading stands with limits')

- **E27b workflow complete** (wf_949a0f6a-3e4; rate:verify returned 07:36). The verifier's findings are in its log
  octa/eval/few_rate/verify/log.md (closing entry 'THE FINDINGS', 07:34, sections F0 to F11; the harness refused it
  a report file), code in verify/code, outputs in verify/out.
- SOUND: diagnosis again from the first test's records by its own code; addendum written once at 04:50:02 and its
  hash in 83 of 83 records; guards the first test's byte for byte, 261 planted checks; the copy differs from the
  first test in steps and peak rate alone; every table again from the records; FIVE cells trained again to the last
  digit; no test image touched.
- WHAT STANDS: at twenty labels no start reads against scratch at equal rates on either test (not a threshold
  effect, not one image or draw). 'No help at twenty labels' is real and is not the slower rate.
- WHAT THE CHECK CORRECTS (wording, three faults of severity B):
  (1) 'it was the schedule, not the pictures' is a fair description for THREE starts of four; for g1s_units_svc
      (the stricter label) the rate accounts for 1.0 to 1.7 of its 1.8 points (0.8 remain when both run at 0.0003,
      0.1 when both at 0.002); by the rule fixed beforehand the answer is 'it depends' and 'not shown'.
  (2) On Giarratano the low rate cost scratch MORE than the starts (scratch +0.98 points from the higher rate, the
      starts +0.18 to +0.55): at the equal low rate the starts were ahead of scratch by 0.1 to 0.6 points. No
      handicap of the starts there.
  (3) THE FEW-LABEL GAINS OF THE FIRST TEST (k = 1 and 5; OCTA-500 above all, the one clean validation part) are
      differences between a start at 0.0003 and scratch at 0.002 and HAVE NEVER BEEN MEASURED AT EQUAL RATES; on
      Giarratano at k = 1 the +5.8 and +5.9 points became +1.8 and +1.1 at 0.002 (half of the fall is the foveal
      draw and the threshold grid). 'Not examined' is what the numbers bear, not 'the first reading stands'.
  Also: nowhere at equal rates is a set of the project shown to be a better start than the earlier simulator or
  than random curves, apart from one cell; LONG has no arm at equal rates (its reading is an inference); with five
  validation images a floor of 0.010 cannot tell 0.0098 from 0.0103.
- MY CAPTION OF 06:45 TO THE OWNER said 'the deficit ... was the slower rate and not the pictures' for every start:
  TO CORRECT in chat and in the log (three of four; for the fourth most of it).
- WHAT WOULD SETTLE IT (the verifier): scratch at the slow rate and a pre-trained start at the fast rate, with one
  and five labels, on OCTA-500, and a second training of each start; under a new addendum before any test part is
  opened. -> E27c (task #50), launched next. E35 (larger network, task #51) after E27c's tables.
- Tasks: #48 completed; #50 and #51 created.

## Added 07:40 UTC, 4 Dec: E27c LAUNCHED (few-label gains with both arms at the same rate)

- **E27c: run wf_d7c79108-33c, task wrz2haoel**, launched 07:40. Script octa/tools/wf/few-labels-equal.js
  (equal:build -> equal:verify); args saved in octa/tools/wf/args/call_20261204T0740_few-labels-equal.json (the SAME args
  are needed for a resume: Workflow({scriptPath, resumeFromRunId: 'wf_d7c79108-33c', args: <that file>})). Folder
  octa/eval/few_equal/ (build/, verify/); notes to it as octa/eval/few_equal/NOTE_FROM_THE_COORDINATOR_<time>.md.
  Design: start crossed with rate (0.002 and 0.0003) on OCTA-500 at k = 1, 5, 20, three draws, scratch and the
  four starts, two trainings of every start (they exist in eval/weights), the stroke-label arm of the earlier
  simulator if the budget allows, then the missing cells on ROSE-1 superficial and Giarratano; reading rule: a
  start against scratch at EACH equal rate, a gain only where both agree. Its queue takes turns with E33's.
- E35 (a larger network; task #51) follows E27c's tables: not launched.
- 07:41: experiment log written at 07:41: 'Last update' paragraph .13388 hash 2d56506a; row E27b status paragraph
  .237330 'Done (4 Dec, checked: stands with limits)' (hash 8aaaa08e) and a check paragraph .266236 in its result
  cell; H19 status paragraph .240044 (hash d5d53771) and an evidence paragraph .267918; NEW ROWS: hypothesis H20
  (.268571: the few-label gains are partly the unequal rates) and experiment E27c (.269319; hypotheses H19, H20).
  octa/eval/FOR_THE_FINAL_COMPARISON.md has items 6 to 8 (added 07:38). The correction of my 06:45 caption goes to
  the owner in chat with this turn.

## Added 07:45 UTC, 4 Dec: check-in of 07:43; the instrument's wave c merged, wave d running

- Machine at 07:43: load 3.9, 13.7 GB memory available, 10.5 GB disk free; dmesg still counts THREE kills.
- **E34 (wf_0f7ef822-0fd): integrate:c DONE; wave d RUNNING (build:6, build:7a; then 8a, 11a).** The integrated
  branch: wip/octa-instrument at a46633d (merge 33ffd88 of wip/octa-c, then one commit of tests). 1,210 passed in
  one run (the eight instrument files 1,029; engine, network, dataset, packaging 181). THE MERGE CONDITION OF
  PACKAGE C HOLDS: every picture of every preset is byte for byte what it was (24 + 36 shots compared, 0 differ).
  Worktrees of wave d created by the integrator (wt/octa_6, octa_7a, octa_8a, octa_11a).
  PASSED ON TO ME AND DECIDED at 07:44 (third bullet of 'A rule of the machine' at the start of 10.2 of
  octa/design/instrument_v3/instrument_spec_v3.md; the text before:
  instrument_spec_v3_before_coordinator_insert_0744.md): five more numbers set the length of a filter kernel
  without an upper bound (Preset.smooth_px, the sigma of Display.local_background, the beam through
  beam_fwhm_um, scan_duty and Acquisition.defocus_um): NO FILTER KERNEL IS LONGER THAN THE AXIS IT FILTERS; a
  number that asks for more is refused with a ValueError at the first door where it meets a grid; package 6 (it
  has acquire.py) writes it, else the integrator of wave d; the radius of the beam's kernel gets a name that
  motion.reach_px (package 7a) can take. build:6 STARTED BEFORE THIS WAS WRITTEN: check integrate:d's result.
  Also from the integrator: T-A20 stores SHA-256 of the two Triton presets' JPEG pictures, which can move with
  another JPEG library (the message of the test names a numerical library, not the codec): for the review.
- E27c (wf_d7c79108-33c): equal:build running since 07:40.
- Port: wave 2 (build:e, build:f). E33: queue 20 jobs done, none failed. E32: judge running.
- Picture sent to the owner at 07:44 (my caption says 07:46: I wrote the time without reading the clock):
  nfl2/build/sheets/for_the_owner_triton_3mm_densest_corner_enlarged.png (simulated only).
- Experiment log: 'Last update' paragraph .13388 written 07:45, hash 65a1e0bf.
- Check-in re-armed at 07:45 for 08:13 (trigger [identifier left out]).

## Added 08:14 UTC, 4 Dec: check-in of 08:13; E33's QUEUE IS HELD BY ITS OWN BUILDER'S SHELL COMMAND

- Machine at 08:13: load 4.6, 14.3 GB memory available, 10.5 GB disk free; dmesg still counts THREE kills.
- FOUND: E33's queue (tt_queue.py pid 21082) has started nothing since 08:05:56 ('waiting: a queue that has
  priority is running'). Its priority_queues() matches any process whose command line holds 'fd_queue.py' or
  ('/octa/eval/few' and 'queue'). E27c's builder found that at 08:01 and wrote fe_turns.py (ONE job per call of its
  queue, then a gap of 30 s for the other queue). But E33's OWN BUILDER keeps a shell loop alive (pid 21478 at
  08:14) whose text holds the other experiment's log path and the word queue: it matches the detector, so E33's
  queue misses every gap. E27c meanwhile runs alone at one job a minute (12 of 275 done at 08:13), half idle.
- DONE: octa/macula/transfer_by_trees/NOTE_FROM_THE_COORDINATOR_0814.md (its builder counts the NOTE files after
  every wait, so it will see it when its loop ends). No process touched. CHECK AT THE NEXT CHECK-IN that E33's
  queue log shows starts after 08:14; if it does not, write a second note to E27c's builder
  (octa/eval/few_equal/NOTE_...) to lengthen its gap, and think again.
- Runs otherwise: port wave 2 (build:e, build:f); E34 wave d (build:6, build:7a); E32 judge; E27c equal:build
  (addendum fixed, SHA-256 0bbb0227...; 275 jobs planned).
- 08:15: picture sent to the owner at 08:15 (transfer_by_trees/build/sheets/looking/giarratano__centre__eyes_6501_to_6504.png,
  simulated only), with the news of the stalled queue. Experiment log: 'Last update' paragraph .13388 written 08:15,
  hash 707a702f. Check-in re-armed at 08:15 for 08:33 (17 minutes, to see E33's queue; trigger
  [identifier left out]).
- 08:15: E33's queue STARTED A JOB AGAIN at 08:15:11 (it had waited 555 s): its builder's loop had ended and a gap of the other queue was free. Whether it keeps alternating depends on its builder's next commands (the note of 08:14 says what to avoid): look again at 08:33.

## Added 08:33 UTC, 4 Dec: E32 COMPLETE AND JUDGED ('fit to replace the bed: yes, in macular fields only')

- **E32 workflow complete** (wf_5466f535-ea5; the judge returned about 08:32). Report:
  octa/round3/nfl2/judge/report.md (and report.json, log.md, code/, sheets/; 287 MB).
- THE VERDICT: the mended bed can replace round 1's bed IN MACULAR FIELDS, with the faults named. Nothing of the
  bed on no way, blind or an island in 103 fields of 18 eyes (ten of them judging eyes the builder never built);
  the judge's builds have the delivered bytes (14 of 14); the builder's numbers are the networks' numbers. Of the
  eight faults: 1 closed for the bed; 2, 3, 6, 8 better (the builder said 2 and 8 closed); 4, 5, 7 declared
  misses, rightly.
- ON A FIELD WITH THE NERVE HEAD it is the best of the three beds by every row and should stand in the prototype,
  BUT ITS HEAD RULE IS NOT FIT TO BE FIXED IN THE SPECIFICATION: the head hangs on 391 to 594 ruler-straight ties
  per disc field to the nearest end of ANY drawn piece (28 to 44 % on a vessel wider than 30 um, 6 to 10 % on one
  wider than 100 um), through which a fifth of a disc field's inflow runs by the judges' solve; the request's
  feeding and draining twigs are not read; NOBODY HAS SEEN A RENDERED NERVE HEAD; the amended text builds another
  head than the delivered one (1.8 item 5) and leaves seven conventions unsaid.
- **THE MOST IMPORTANT FINDING IS THE PATTERN'S, NOT THIS BED'S:** in two judging eyes (6801, 6803) the pattern
  leaves 1.13 and 2.77 mm of the SUPERFICIAL bed on no way (17 and 34 vessels) in the field proper of a 4 mm
  macular field, and the mended bed hides it by linking to these patches ('revive'), whose blood then stands
  (0.02 to 0.16 mm/s where the bed around has 0.67 to 0.69). With eye 6701's island that is THREE eyes of the
  judges' in which the pattern's removal leaves dead superficial bed. 'A count of 0 vessels on no way in a field
  larger than 3 mm should be taken without the bed too.'
- Also: a sixth of the bed that stands before the 'ears' is never made (made over asked 0.79 to 0.92); the
  published spacing beyond the disc margin (30 to 42 um, Yu 2015) is met only in eyes denser than the mean (40.7
  to 62.0 um in the four judging eyes, with either rule); picture rows do not move in either direction; the
  ladder look is gone and an even combed texture stays (an AI vision model's look: the judge would want a
  person to look at the three drawings of the graph and at a rendered nerve head).
- THE JUDGE'S LIST FOR THE PORT: mend the pattern's removal and turn revive off; decide what a tie may hang on;
  complete the amended text from the code; build the interface (it has to be called AFTER the removal of dead
  branches and the ties of bare terminals; the request lacks the flag 'left standing on no way' per piece of
  every bed, the pieces between beds and the superficial lumens, the written places of the other beds' nodes,
  the graph node at each end of every drawn piece, drawn pieces 0.40 mm farther out on the head; the return
  needs role, bed and kind per piece and 'written where it stands, no waviness, no cut'; reach is two numbers).
- MY PLAN FOR AFTER THE PORT'S CHECKPOINT (nothing is launched; the port carries the old rule to the checkpoint):
  P1 the pattern's removal (dead patches and islands of the superficial bed in fields larger than 3 mm: eyes
     6701, 6801, 6803), with a bound that is a sum and tests on those fields; new reference networks after it;
  P2 the nerve fibre bed behind its interface: first a short design round on WHAT A TIE MAY HANG ON (the
     feeding and draining twigs of the request, not any wall) and on the order of the calls, then a builder
     with revive off, a rendered nerve head, and a judge;
  P3 determinism between machines; P4 the review list of RUNS.md 06:46.
- Task #46 completed (the mend and its judgement); the plugging-in is P2, a new task.

## Added 08:35 UTC, 4 Dec: check-in of 08:33

- Machine at 08:34: load 4.6, 13.9 GB memory available, 10.5 GB disk free; dmesg still counts THREE kills.
- THE TWO TRAINING QUEUES ALTERNATE since 08:15: E33's starts a job each time after waiting about 35 s for one
  job of E27c's (08:15, 08:23, 08:28, 08:33); E33 23 of 36 trainings, E27c 18 of 275 jobs at 08:34. When E33's
  queue ends (about 09:30) E27c runs alone (about three hours).
- Runs: port wave 2 (build:e, build:f); E34 wave d (build:6, build:7a); E27c equal:build; E33 trees:build.
  E32 complete and judged (section above).
- Pictures sent to the owner at 08:35 (two drawings of the judge: nfl2/judge/sheets/
  graph_eye6001_6mm_window_2mm_nasal_three_beds.png and graph_eye6002_nerve_head_temporal_margin_mended.png;
  the graph only, no renderer, no real scan), with the judge's two questions for a person.
- Experiment log at 08:34/08:35: 'Last update' paragraph .13388 hash f6fa09cf; row E32 status paragraph .220663
  'Done (4 Dec, judged: fit for macular fields only)' (hash 67d5d318), judge paragraph .274543 in its result
  cell; NEW DECISION ROW D21 (.275947); a TENTH entry in 'Questions for the owner' (paragraph .277944).
- Check-in re-armed at 08:35 for 09:03 (trigger [identifier left out]).

## Added 08:38 UTC, 4 Dec: E36 LAUNCHED (the pattern's dead patches); disk freed

- **E36: run wf_29be3d97-221, task wgxsjp8lm**, launched 08:38 (its notes say 08:40: I wrote that without reading the clock). Script octa/tools/wf/pattern-dead-patches.js
  (dead:mend -> dead:judge); args saved in octa/tools/wf/args/call_20261204T0838_pattern-dead-patches.json (the SAME args
  for a resume). Folder octa/round3/dead/ (build/, judge/); notes to it as
  octa/round3/dead/NOTE_FROM_THE_COORDINATOR_<time>.md. It is P1 of task #52 as a design round ON THE PROTOTYPE:
  how common and how wide the branches are that step 11 leaves standing on no way (shaping eyes 6001 to 6008 and
  new ones 6901 to 6916; fields of 3, 4 and 6 mm), which step makes them, candidates measured, one rule built
  in a copy of the prototype, the amended text of step 11 from the code, then an independent judge on eyes 6701,
  6702, 6801 to 6804 and 6921 to 6936. Nothing of it goes into the package before the port's checkpoint.
- DISK: freed 2.4 GB at 08:37 (scratch folder integration/traits: the grown states, networks and evaluation data of
  the calibration of 29 and 30 November, which is merged and documented; LOGs and scripts kept; a note
  DELETED_FOR_DISK_SPACE.md lies there). 12.9 GB free at 08:37.
- 08:39: experiment log written at 08:39: 'Last update' paragraph .13388 hash eb380fee; NEW ROW E36 (.278732). Task #52 in progress (its P1 is E36). The next check-in (09:03, trigger [identifier left out]) has no word of E36: READ THIS SECTION: E36 wf_29be3d97-221 (task wgxsjp8lm), folder octa/round3/dead, log row .278732.

## Added 09:06 UTC, 4 Dec: check-in of 09:03; port packages E and F and instrument package 7a returned

- Machine at 09:03: load 3.2, 13.9 GB memory available, 12.6 GB disk free; dmesg still counts THREE kills.
- Queues at 09:03: E33 30 of 36 trainings, E27c 24 of 275 jobs, none failed; they alternate.
- **Port (wf_1c3bab99-32e): build:e and build:f DONE; build:g and build:l RUNNING; c2 to come.**
  - E: wip/port-e at 93b77b6. beds.grow_bed(...) -> Bed and Places; tests/test_retina_beds.py 174 tests. With
    grow_bed behind an adapter in the place of field.grow_bed the generator saves the three reference networks BIT
    FOR BIT and the stage records of the nine beds show no difference. Left to me: lumen_clip is not read by
    grow_bed (constants of the module); two places at one point are one node to a bed (24 to 27 pairs per
    reference eye: a drawn artery and a drawn vein at one point; mostly the vein's node); names of pieces are not
    unique (12 to 50 of about 80,000 per bed).
  - F: wip/port-f at 88c27c8. retina/fields.py (1,407 lines; Drawn, BedFields, drawn(), in_box, ...) and
    tests/test_retina_fields.py (67 tests; tests 36 to 40). Against the prototype (outside the repository):
    everything to the last bit BUT last digits of depths, sleeve numbers and lengths, ALL from four functions of
    layers.py that compute in another order (vessel_depth, bed_depth(1), blend, bed_length); with them in the
    prototype's order (class InItsArithmetic in port_f_work/common.py) the three reference networks are saved
    byte for byte. Q1 CANNOT HOLD UNTIL layers.py IS CHANGED. near_fovea (+0.75 mm) and large_from_disc (0.3)
    follow the specification and differ from the prototype outside the reference fields.
- DECIDED BY ME at 09:04 (entry 6 at the end of 9.0 of octa/design/v3/capillaries_spec_v3.md; the text before:
  capillaries_spec_v3_before_coordinator_insert_0904.md; note NOTE_FROM_THE_COORDINATOR_0904.md for C2, the
  integrator of wave 2, H1 and H2): THE INTEGRATOR OF WAVE 2 CHANGES layers.py to the prototype's order of
  operations in those four functions, with a test, and shows F's substitution byte for byte; C2 takes F's
  reference plan and layers into tests/reference; near_fovea and large_from_disc stay as specified; lumen_clip
  and two-places-at-one-point are kept to the checkpoint and go to the review; facts for H1 and H2 (names not
  unique; the direction of a Drawn piece; np.interp for the outline; the tangent).
- ADD TO THE REVIEW LIST OF THE PORT (RUNS.md 06:46): lumen_clip read by nobody; two places at one point;
  near_fovea and large_from_disc as rules that the prototype did not have (documents).
- **E34 (wf_0f7ef822-0fd): build:7a DONE (wip/octa-7a at a5a2622: octa/motion.py, 650 lines, 207 tests; the
  nine instrument files 1,249 passed); build:6 and build:8a RUNNING; 11a to come.** 7a read my insert of 07:44
  and keeps no kernel longer than its axis; it reports that package 6 has a refusal for wide beams in its
  worktree. The acquisition does not take a plan yet (7b).
- E36 (wf_29be3d97-221): dead:mend running. E27c: equal:build running. E33: trees:build running.
- Picture sent to the owner at 09:05 (my caption says 09:06): updates/package_grow_bed.png, drawn by
  updates/draw_package_grow_bed.py with PYTHONPATH=wt/port_e/src:wt/port_e/tests (the bed of the port's test 21).
- Experiment log: 'Last update' paragraph .13388 written 09:06, hash 50ec0489.
- Check-in re-armed at 09:06 for 09:34 (trigger [identifier left out]).

## Added 09:36 UTC, 4 Dec: check-in of 09:34; E33's queue ended

- Machine at 09:34: load 3.7, 14.2 GB memory available, 12.4 GB disk free; dmesg still counts THREE kills.
- **E33's queue ENDED at 09:30:36: 43 jobs (36 trainings), 0 failed.** Its builder makes the tables now (a PyTorch
  process at nice 19 was running at 09:34, for which E27c's queue waited); then trees:verify.
- E27c: 31 of 275 jobs at 09:34; alone on the queue from now on.
- E36 at 09:34 (its log.md; unchecked): census on 24 eyes, interior of 37 fields: dead branches by width 1,074 of
  0.1 to 0.2 mm, 243, 76, 20 of 0.4 to 0.5, 6 of 0.5 to 0.6, 3 of 0.6 to 0.75, none wider; all of the
  superficial bed; with round 1's bed 0 in the graph nothing is left in 70 of 72 fields (that bed carries them,
  as 'revive' did). CAUSE in its first cases: tissue between the sleeves of drawn arteries. Candidates of kind
  (b) on eye 6911 at 4 mm: a join to another bed leaves the blood standing (0.05 mm/s); a vessel from a drawn
  artery makes it race (19 mm/s); THE PROTOTYPE'S OWN CAPILLARY UNDER AN ARTERY (under_artery_every, switched off
  there) gives 1.98 mm/s, the speed of the bed. Its copy of the prototype builds eye 6001 at 3 mm as delivered
  with the default switches.
- Port: build:g, build:l running. E34: build:6, build:8a running.
- Picture sent to the owner at 09:35: octa/round3/dead/build/why/e6906_m4_00_0.70mm.png (a drawing of one dead
  branch between two artery sleeves; simulated network).
- Experiment log: 'Last update' paragraph .13388 written 09:36 and one phrase mended (hash b893141c). A RULE FOR
  MYSELF: nothing in the owner's log points to these run notes; the owner cannot see them.
- Check-in re-armed at 09:36 for 10:03 (trigger [identifier left out]).
- 09:36: THE CHART OF E33 IS READY (looked at; NOT sent: its builder's reading is not back): updates/trees_chart.png,
  drawn by updates/trees_chart.py RUNS OUT from octa/macula/transfer_by_trees/build/runs (43 records). What the
  records show by eye, with no label (my reading, unchecked; the rule is the builder's): OCTA-500 Dice U 0.867,
  S 0.877, B* 0.876, the earlier set of the same recipe 0.875 (so two sets of U-type trees lie as far apart as U
  and S); Giarratano 0.847, 0.848, 0.846; ROSE-1 superficial 0.664, 0.668, 0.666 (earlier set 0.673); ROSE-1 deep
  centre-line F1 0.505, 0.601, 0.567 with single trainings between 0.38 and 0.66. Draw it again when
  trees:build has returned and send it with the builder's reading, marked as unchecked until trees:verify.

## Added 10:05 UTC, 4 Dec: check-in of 10:03; E33's builder returned; instrument package 6 returned

- Machine at 10:03: load 4.9, 13.7 GB memory available, 12.1 GB disk free; dmesg still counts THREE kills.
- E27c: 69 of 275 jobs at 10:03 (k = 20 on OCTA-500 running), none failed.
- **E33 (wf_907dbd68-bca): trees:build DONE (about 10:00), trees:verify RUNNING.** Answer:
  octa/macula/transfer_by_trees/build/answer.md; folder 311 MB. THE BUILDER'S READING (unchecked): by the rule
  fixed beforehand 7 of 8 pairs read NOTHING and 1 reads BETTER (S against U on ROSE-1 deep, +0.096 cl-F1 in all
  three seeds; B* +0.062, 0.004 under its floor); the addendum called a reading on that test alone weak
  beforehand. OCTA-500: S and B* above U by 0.6 to 0.9 of a point in every seed, under the floor of 0.010, and
  the earlier set of U-type trees lies as far above U. 'No reason to change the engine near the macula for the
  sake of pre-training; the sunburst can be written down as a known difference.' FOUND ON THE WAY: the bed
  generator 'units' of round 1 (used for the copied sets) IS NOT LOCAL: 6 % (S) and 4 % (B*) of U's capillary
  pieces 8 mm temporal of the fovea have no partner within 1 um. Picture row: bright lines across the 1.2 mm
  circle 42.5 (U), 31.8 (S), 38.7 (B*), real 20.0. ITS OWN MISTAKE: 13 minutes of waiting from its shell
  commands (my note of 08:14 found it).
- **E34 (wf_0f7ef822-0fd): build:6 DONE (wip/octa-6 at 9a57784: octa/compose.py, 553 lines; reflectance, static
  noise, tails and their removal; 242 tests of its three files; T-A11, T-A12, T-A19 ...); build:8a and build:11a
  RUNNING.** It built the refusal of wide filters with its own bound (a Gaussian with a sigma above 256 pixels
  of its grid). MY AMENDMENT of 10:04 at the start of 10.2 of the instrument specification (text before:
  instrument_spec_v3_before_coordinator_insert_1004.md): that bound stands, my wording 'no kernel longer than its
  axis' is withdrawn, nothing more is to be built for it; the count of floaters gets a bound of 1,000 when
  compose.py is next touched. For the review: psi = 1 for a zone without thickness (deep slab of AngioVue and
  Triton 5.7 % above the reference at such places); B7 asserted as not met; constants of the rules private in
  compose.py.
- Port: build:g, build:l running. E36: dead:mend running.
- Picture sent to the owner at 10:04: updates/trees_chart_1004.png (the chart of E33, with the builder's reading
  marked as unchecked).
- Experiment log written 10:05: 'Last update' paragraph .13388 hash ee9f76f1; row E33 status paragraph .229274
  (hash 234e3d13) and result paragraph .230627 (hash 700b4e36); H18 status paragraph .238849 (hash 56a141d7).
- Check-in re-armed at 10:05 for 10:33 (trigger [identifier left out]).

## Added 10:34 UTC, 4 Dec: check-in of 10:33; port package G returned

- Machine at 10:33: load 5.6, 13.6 GB memory available, 11.9 GB disk free; dmesg still counts THREE kills.
- E27c: 86 of 275 jobs at 10:33, none failed (k = 20 jobs take about 65 s under this load).
- **Port (wf_1c3bab99-32e): build:g DONE (wip/port-g at cf869ac: retina/nerve_fibre.py with NerveFibreRequest,
  NerveFibreBed and radial_capillaries, the rule that is carried; tests/test_retina_nerve_fibre.py 115 tests;
  tests 25 and 26; passes with the AVX-512 and AVX2 paths off); build:l and build:c2 RUNNING.** G ported the
  code against the text of 3.6 in two places (item 3, item 6) and names the rule's real reach (up to 1.0 mm
  where ends are tied, 0.6875 mm stated). Its comparison with the prototype is a script outside the repository
  (port_g_work/substitute_nerve_fibre.py): added to NOTE_FROM_THE_COORDINATOR_0904.md for the integrator of wave 2.
  FOR THE REVIEW LIST: G's two code-against-text places and the reach of the carried rule (moot once the mended
  bed replaces it, D21).
- E33: trees:verify running. E34: build:8a, build:11a running. E36: dead:mend running. E27c: equal:build.
- 10:35: E36's builder CHOSE (its log, 10:08): the removal with a bound of 1.0 mm (the prototype's function with one number changed), joins set aside (capillary joins leave three of four large parts with standing blood; feeds from the artery make it race 3 to 12 times too fast; the hashed capillaries under arteries leave three of nine). CAUSE shown: the sleeves of arteries (built without sleeves every case is gone). COST: holes of up to about 0.2 mm2 in the superficial bed between arteries, nine cases in 24 eyes. MY NOTE octa/round3/dead/NOTE_FROM_THE_COORDINATOR_1035.md: the choice stands; builder and judge measure the largest capillary-free area per field before and after (superficial alone and all inner beds together) and draw the worst gaps; the root (a cell that no pathway feeds or drains) is the plan's and the solve's (work package K), to be written down for it.
- 10:36: picture sent to the owner at 10:35: octa/round3/dead/build/look/e6911_c3_lack.png (blood speeds in two
  joined patches of eye 6911; simulated network), with the builder's choice. Experiment log: 'Last update'
  paragraph .13388 written 10:36, hash d0f965d9. Check-in re-armed at 10:36 for 11:03 (trigger
  [identifier left out]).

## Added 11:08 UTC, 4 Dec: check-in of 11:03; port package L returned; entry 7 of the port's decisions

- Machine at 11:07: load 5.1, 13.4 GB memory available, 12 GB disk free; dmesg still counts THREE kills.
- **Port (wf_1c3bab99-32e): build:l DONE (wip/port-l at 102c66c: vnv/capillary_anatomy.py 5,469 lines, TARGETS 72
  rows = 24 measured / 21 unsourced / 27 required, 99 tests); build:c2 RUNNING (the last of wave 2).** L passed
  decisions on; I DECIDED them at 11:04 as ENTRY 7 at the end of 9.0 of capillaries_spec_v3.md (text before:
  capillaries_spec_v3_before_coordinator_insert_1104.md) and added them to NOTE_FROM_THE_COORDINATOR_0904.md:
  no row of the targets keeps a number that the package cannot measure again. L2 (the rows of a bed) hangs on
  the order of the segment table in the measurers' code -> measured with from_both=True by the report of work
  package I (wave 4), the stored 0.087 / -0.018 / 0.066 goes. H1's length 0.44 +- 0.15 was of a function that
  is not carried over (lumens_side_by_side) -> the row keeps inside_drawn_lumens and is measured again. F8 is of
  venous roots with the margin (with_margin=True). B4: both readings stay as ported. G: the code is the rule up
  to the checkpoint where it differs from the text of 3.6; H2 holds the halo to 1.15 mm for the carried rule.
  AFTER integrate:2 CHECK: (a) layers.py in the prototype's order of operations with a test, F's substitution
  byte for byte; (b) G's adapter in the harness; (c) a1 not in GROW_NAMES; (d) the integrator read entry 7 or at
  least did nothing against it (wave 4's builders read the specification when they start).
- **E36 (wf_29be3d97-221): dead:mend RUNNING, measuring the holes as my note of 10:35 asked (build/gaps/, tool
  code/gaps.py, read by the builder at 10:46).** First four eyes, 6 mm field, largest vessel-free circle of the
  superficial bed before -> after the removal: 6001 171 -> 231 um across, 6002 189 -> 218, 6004 200 -> 242, 6005
  165 -> 225; all inner beds together: 82 -> 89, 86 -> 86, 122 -> 122, 94 -> 94; superficial capillary removed
  per field 11.9, 15.4, 8.9, 8.1 mm; tissue farther than 75 um from a superficial vessel 0.01-0.08 % -> 0.08-0.27 %.
  The builder's own findings at 11:00 (unchecked): nothing left standing in ten eyes; vessels 'on no way' in the
  margins of saved fields (its hypothesis: the cut of the save box; a 7 mm field of eye 6001 queued); bare tips
  of drawn vessels in the built box rise mostly because bed 0 is not laid; 25 to 83 pieces of the deep bed
  without the same piece at a halo of 0.6 mm (hypothesis: growth's reach 0.73 to 0.87 mm, not the removal).
- **E27c (wf_d7c79108-33c): 108 of 275 records at 11:07, none failed; second trainings (_t2) running; it takes
  turns with the training of E33's verifier (pid 12676, v_train.py, nice 5).** The builder LOOKED at the k = 5
  and k = 20 tables of the first trainings at 10:30 and 10:49 and says nothing was changed after the looks
  (its log.md): at rate 0.002 every pre-trained start is above scratch at k = 5 by 1.5 to 2.2 points of Dice,
  RANDOM CURVES AMONG THEM (+1.7), and by 0.3 to 0.8 points at k = 20 (under the floor); scratch at 0.002 is
  above scratch at 0.0003 by 1.7, 1.1, 1.0 points at k = 1, 5, 20. PARTIAL AND UNCHECKED; the looks during the
  run belong into FOR_THE_FINAL_COMPARISON.md when the experiment is read. It expects that the two blocks d1p
  (four starts at 0.0003, k = 1, ROSE-1 superficial and Giarratano) will not fit the budget (addendum 4.11).
- E33 (wf_907dbd68-bca): trees:verify RUNNING (it trains: null2 sets made at 10:42). E34 (wf_0f7ef822-0fd):
  build:8a, build:11a RUNNING.
- Picture sent to the owner at 11:08: updates/e36_largest_gap_eye6005_1108.png (the builder's drawing of the
  largest gap of eye 6005, simulated network only), with the numbers of the four eyes, marked as not judged.
- 11:09: experiment log: 'Last update' paragraph .13388 written 11:09, hash cdada89e. Check-in re-armed at 11:09
  for 11:37 (trigger [identifier left out]).
- 11:13: **PREPARED FOR THE PORT'S RESUME AFTER THE CHECKPOINT: octa/tools/wf/args/prepared_capillary-port_after_checkpoint.json**
  = the script's own review instructions plus the review list that I collected (the ten points for the reviewer
  of the specification: entries 1-7 of 9.0, regression weights, border of occupancy, lumen_clip and two places at
  one point, near_fovea / large_from_disc, parameters that no test holds, the nerve fibre bed's two places and its
  reach, layers.py's order of operations, TARGETS measured again, Q1 only in the reference environment; three for
  the maintainer: where the reference lives, the scratch comparison scripts, the suite's time). At the checkpoint
  resume with Workflow({scriptPath: capillary-port.js, resumeFromRunId: "wf_1c3bab99-32e", args: <that file's
  object>}) INSTEAD OF args {}: review_specification and review_maintainer enter the two review prompts only, so
  waves 1a to 3 replay from the journal (dry run with these args at 11:13: runs through to 'checked'). Notes for
  the integrators of waves 4 and 5 can ride in args.resume_notes {"integrate:4": "...", "integrate:5": "..."}
  (the script appends them to those prompts): if E36's judge has ruled by then, the raised bound of the removal
  (task 52, P1) can go to wave 4 that way, with the reference test held at the old bound.
- A RISK FOR THE LATER MERGE OF THE TWO SIDE BRANCHES: the port changes the order of operations of four functions
  of retina/layers.py (entry 6). The instrument reads depths of the layer model and stores hashes of pictures
  (T-A20, the byte-identical pictures of its tests). When the instrument branch meets the port's layers.py, a depth
  can move in its last digit and a stored hash with it: after the merge run the instrument's tests FIRST, and
  where only hashes moved, say so and store them again on this machine; also search the merged layers.py for
  'his' (the instrument branch's lines 196-197).
- 11:16: **LAUNCHED 'gap-yardsticks' (wf_dfc43b1b-146, task wctbk0fak; script copy octa/tools/wf/gap-yardsticks.js;
  no args; reading only, no computing):** five papers on the sizes of spaces between capillaries in healthy eyes
  on OCT angiography (Krawitz 2018, Schottenhamml 2016, Terada 2022, Jeremic 2025, Salz 2016), one reader and one
  checker per paper, two agents at a time. Resume after a restart: Workflow({scriptPath: that copy,
  resumeFromRunId: "wf_dfc43b1b-146"}). WHEN IT RETURNS: (1) a second note for E36's judge in octa/round3/dead/
  with the checked numbers (the first, NOTE_FROM_THE_COORDINATOR_1116.md, has Chen 2021 and the abstract of Krawitz
  2018 and asks the judge for the share of tissue beyond 30 um and the sizes of closed spaces before and after);
  (2) rows in the literature log for the papers that are not in it (Krawitz, Schottenhamml, Terada, Salz; Jeremic's
  row brought up from 'abstract'); (3) if a number is fit to be a row of the targets, it goes to the review list,
  not into the package by my hand. Found on the way: the literature log already holds Chen 2021, Liu 2021, Szpernal
  2023 and Lo 2020 on intercapillary areas.

## Added 11:22 UTC, 4 Dec: E33 RETURNED (trees:verify): 'the reading stands with limits'

- **E33 (wf_907dbd68-bca, task wea0t9aq6) COMPLETED 11:19** (journal and result written 11:19:15; I first wrote 11:17 without the clock)**.** Report: octa/macula/transfer_by_trees/verify/report.md.
  STANDS: rules fixed before training; no test part opened (strace of the scoring runs; 26 of 26 guards); four eyes
  rebuilt to the byte under U, S, B*; U is the pinned engine's eye; all 43 networks scored again exactly, one
  training again bit for bit; by the rule 7 'nothing', 1 'better'. DOES NOT STAND: 'differ in the trees and in
  nothing else' (fault A1): the round-1 bed generator 'units' hangs its units on the terminals of the node table,
  so S and B* are other DRAWS of the bed (picture correlation with U 0.35 / 0.47 against 0.88-0.93 for the same bed
  under other noise). The checker's NULL SET (U's trees, bed and noise drawn again; verify/work/null2/sets/U,
  trainings verify/work/trainings/null2_*) reads 'better' than U on ROSE-1 deep by the builder's rule (+0.076,
  +0.082; S +0.096, +0.098) and takes half of the edge on OCTA-500 (+0.004 of +0.009); S and B* read nothing against
  it. U IS A LOW DRAW on ROSE-1 deep and OCTA-500. Also not standing: the 'one case of eight', S against B* on the
  deep test, the 'lower' on Giarratano (region 27 alone). CANNOT SAY: an effect of the trees below a re-draw of the
  bed (about 8 points deep, 0.3-0.8 of a point OCTA-500). NOT CHECKED: one null draw on two tests; 35 of 36
  trainings not run again; the look is an AI vision model's.
- MY READING AND WHAT I DID (11:22): D18 stands (no engine change for pre-training); H18 'not supported'; NEW H21
  (differences between sets so far are within the scatter between draws of one set) and NEW D22 (every comparison
  of sets gets a null set and a floor from draws) in the experiment log: row E33 status .229274 (hash 8aaaa08e),
  check paragraph .291018, H18 status .238849 (hash 96a8253e), H21 row .293672, D22 row .294704. Chart with the null
  set sent to the owner at 11:21 (updates/trees_null_chart_1121.png, script updates/trees_null_chart.py RUNS NULL
  OUT), with the correction of what I passed on at 10:04. FOR_THE_FINAL_COMPARISON.md: items 9 and 10 added. Note
  for E27c's builder and check: octa/eval/few_equal/NOTE_FROM_THE_COORDINATOR_1122.md (one draw per start; no
  ranking of starts; nothing further trained). Task 47 completed.
- FOLLOWS FOR E35 (the larger network) AND FOR EVERY LATER SET: a null draw per kind in the design; sets built
  with the ported pattern (tissue-keyed, local) once it is in the package.
- Last numbers in the log: H21, E36, D22 (E30 and E35 reserved).
- 11:26: **LAUNCHED E27d 'few-labels-draws' (wf_c70a0728-f70, task wt5grofxk; script octa/tools/wf/few-labels-draws.js;
  args octa/tools/wf/args/call_20261204T1126_few-labels-draws.json; folder octa/eval/draws/; draws:build ->
  draws:verify).** Question (H21, D22): after 1, 5, 20 real labels of OCTA-500, how far do two starts lie apart
  that were pre-trained on two draws of one set, beside two trainings of one draw? Material that exists: the tree
  experiment's set U (3 saved networks), its checker's null set (3 saved networks), the earlier set of other eyes
  (2), scratch; both rates; 162 trainings planned, budget 150 minutes of its own queue; it takes turns with E27c's
  queue (which has priority) as E33's queue did; a priority queue is recognised by the script name fd_queue.py
  alone. Resume after a restart: Workflow({scriptPath: that script, resumeFromRunId: "wf_c70a0728-f70", args: <the
  args file's object>}). WHEN IT RETURNS: log row E27d (to be made now), H21, the limit beside E27c's tables, and
  how many draws E35 needs. Dry run passed at 11:26. Machine at 11:26: load 3.5, 14.1 GB available.
- The path of E33's set U for OCTA-500 is octa/macula/transfer_by_trees/build/sets/U/g1lumen_units_inner (not
  build/sets/tbt_U_...: corrected in the script before launch).
- 11:27: experiment log: row E27d made (.295756, status 'running', hypotheses H21, H19, H20); task 53 for it.

## Added 11:29 UTC, 4 Dec: instrument package 8a (labels) returned; five decisions written into the specification

- **E34 (wf_0f7ef822-0fd): build:8a DONE (wip/octa-8a at f95ceb8: octa/labels.py 1,819 lines; labels(scene, shot,
  slabs, fine, policies), Policy, POLICIES (five start records), POLICY_EVIDENCE, CALIBRATIONS (empty), LABELS;
  tests/test_octa_labels.py 102 cases, 24 mutants caught); build:11a RUNNING; then integrate:d.**
- DECIDED BY ME at 11:29 at the start of 10.2 of octa/design/instrument_v3/instrument_spec_v3.md (text before:
  instrument_spec_v3_before_coordinator_insert_1129.md): (1) the specification stands over the brief: label rules
  rest on the training parts proper incl. OCTA-500 10301-10440, presets use OCTA-500 not at all; the four start
  values that rest on all pictures of a set keep their mark until measured again on training parts (E30 does
  that); (2) the vessel of a pixel as 8a built it; (3) 8b lets the scene carry node numbers and finds chains by
  them (two nodes at one place); (4) 8b multiplies e_S and the ridge by the composition's flow factor (shadow,
  vignette, tilt); (5) five as-built points for the reviewers. The integrator of wave d sees 8a's own report
  (delete 'background' and 'tails' from labels._WITHOUT_A_STEP; the tripwire test).
- E30 (labels drawn from the truth with the graders' choice) can be planned for after integrate:d: it uses
  labels.py's policies as data, measures the four start values again on training parts alone, and BY D22 HAS A
  NULL DRAW PER KIND OF SET. Its trainings wait for the queues of E27c and E27d.

## Added 11:39 UTC, 4 Dec: check-in of 11:38

- Machine at 11:38: load 4.2, 14.2 GB memory available, 12 GB disk free; dmesg still counts THREE kills.
- Port (wf_1c3bab99-32e): build:c2 RUNNING (alive at 11:29: with_its_arithmetic.sh in port_c2_work; it is taking
  F's reference layers into tests/reference). E34: build:11a RUNNING (vnv/octa_continuity.py in its worktree).
  E36: dead:mend RUNNING. E27c: 149 of 275 records at 11:39, none failed. E27d: draws:build RUNNING since 11:26
  (its log: the eight saved networks found and of one recipe by their records; queue to be dr_queue.py).
  gap-yardsticks: 1 of 5 papers read at 11:38 (the readers work with the full texts; alive).
- **E36, holes on 20 of 24 eyes (builder's gaps/ records, 6 mm field): superficial bed, largest circle without a
  vessel 165-273 um as delivered (median 203), 194-283 um after the removal (median 234); in 15 of 20 eyes the
  largest hole after is one that the removal made, in 5 it was there before (193-273 um); all inner beds together
  80-122 um, unchanged in 19 of 20; removed per field 5.5-16.0 mm of superficial capillary (median 8.6); tissue
  farther than 75 um from a superficial vessel 0.008-0.242 % before (median 0.057), 0.055-0.371 % after (0.132).**
  So the delivered pattern already has holes of 190-270 um in some eyes. Not judged.
- Picture sent to the owner at 11:39: updates/gaps_chart_1138.png (script updates/gaps_chart.py GAPS_DIR OUT
  [FIELD]; grey = as delivered, blue = after the removal; the two colours pass the validator's separation checks,
  the grey fails its chroma floor on purpose: it is the reference).
- Experiment log: 'Last update' paragraph .13388 written 11:39, hash 27d866bc.
- Check-in re-armed at 11:39 for 12:07 (trigger [identifier left out]).
- Tasks: 47 (E33) completed; new 53 (E27d, in progress) and 54 (E30, pending).

## Added 12:11 UTC, 4 Dec: check-in of 12:07; three packages and E36's builder returned

- Machine at 12:07: load 1.7, 14.6 GB memory available, 12 GB disk free; dmesg still counts THREE kills.
- **Port (wf_1c3bab99-32e): build:c2 DONE (wip/port-c2 at 83f1dae: tests/test_reference_prototype.py 103 tests;
  reference_layers, ReferencePlan, the substitution of D, the prototype's nerve fibre bed through the interface;
  F's substitution holds Q2-Q5 and FAILS ITS BYTES until layers.py has the prototype's arithmetic, on purpose);
  integrate:2 RUNNING.** C2's warning: the arithmetic of vessel_depth keeps the ramp of large_from_disc (F's
  scratch class has a step and fails the layers of the reference). DECIDED BY ME at 12:10 as ENTRY 8 at the end of
  9.0 of capillaries_spec_v3.md (text before: capillaries_spec_v3_before_coordinator_insert_1210.md; note
  NOTE_FROM_THE_COORDINATOR_1210.md): the halo of the reference stays 1.0 mm (test 50 at 1.0 says what it finds,
  at 1.15 it holds); G's rule through the interface is held by nobody yet (whoever builds capillaries.network
  does it); tolerances outside the reference environment = three times C2's measurements (at most 4 nodes of
  132-148 thousand, 85 nodes without a partner, 107 pieces alone, 17 lumens); layer_params.json pinned.
- **E34 (wf_0f7ef822-0fd): build:11a DONE (wip/octa-11a at 124d44a: vnv/octa_continuity.py, 60 public names,
  85 tests; 0 differences from the reference code in 124 million values); integrate:d RUNNING.** Nothing passed
  on for me; for packages 9 and 11b: QUANTITIES is a dict, continuity() returns ten numbers, 'valid' is the
  region in which the bed is read (parafovea()).
- **E36 (wf_29be3d97-221): dead:mend DONE (about 11:55), dead:judge RUNNING since 11:56.** Builder's account
  (octa/round3/dead/build/design.md, spec_step11_amended.md): rule = the prototype's with the bound 1.0 mm;
  nothing left on no way in 62 fields built and 96 scanned; A1 15.6 million pieces, 0 different; H3 NOT met (0.79
  / 0.84 / 0.85 % taken against 0.5). **THE ORDER IS THE LARGER COST: laying bed 0 after the removal takes 3.0 /
  6.3 / 10.0 mm of superficial bed per field and makes the largest gap in 19 of 24 eyes; the bound in none. With
  round 1's bed in the graph ({"bed0": "before"}) and the bound 1.0 nothing is left and 1.1 mm more is taken in
  96 fields together; but what only bed 0 carried ran slowly (45 % of its length below a tenth of its bed's
  mean).** Root: tissue between two arteries is fed in the engine below vessel level; the pattern has no pathway
  inside a sleeve (for work package K). Graph measure for my note of 11:16: tissue beyond 30 um of a superficial
  centre line, ring 0.5-1.5 mm: 7.1 +- 1.7 % before, 7.5 +- 2.0 % after (9 eyes; Chen 2021 on pictures: 3.8 +-
  1.1 %). MY NOTE OF 12:09 to the judge (octa/round3/dead/NOTE_FROM_THE_COORDINATOR_1209.md): build and weigh
  both orders on the judging eyes; the decision is mine after its reading. 31 MB in build/tmpnet/ can be deleted
  (the builder's removal was refused by the harness; I leave it: disk is at 12 GB).
- E27c: 171 of 275 at 12:10. E27d: addendum fixed 11:46 (8 minutes before its first training), planted cell equal
  to E27c's record number for number, 17 of 162 trainings at 12:10; the two queues alternate one for one, so
  E27c's queue ends about 15:00 and E27d's later.
- gap-yardsticks: five read, one check done, two running, two waiting at 12:11.
- Picture sent to the owner at 12:10: updates/e36_worst_gap_eye6908_1210.png (the builder's drawing of the worst
  hole, simulated only) with the finding about the order, marked as not checked.
- Experiment log: row E36 status .278739 (hash 466700c6) and result .279902 (hash 5eb26bb9) written 12:10; 'Last
  update' paragraph .13388 written 12:11, hash 4d3d06ac.
- Check-in re-armed at 12:11 for 12:39 (trigger [identifier left out]).

## Added 12:36 UTC, 4 Dec: the literature reading 'gap-yardsticks' RETURNED (12:32); numbers to the judge and the log

- **gap-yardsticks (wf_dfc43b1b-146, task wctbk0fak) COMPLETED: five papers, a reader and a checker each; the
  checkers found no wrong number (one wrong page count, one caution that was the reader's own inference).** Full
  record: /tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/tasks/wctbk0fak.output.
  WHAT THE PAPERS GIVE FOR HEALTHY EYES (pictures, not graphs):
  Jeremic 2025 (PLEX Elite 6x6, superficial slab, one acquisition; group 0 = 152 eyes, 52 healthy): share beyond
  30 um of a vessel 9.85 % whole image; inner-ring quarters 4.4-10.7 %; outer-ring quarters 0.7 % (nasal) to 18.6 %
  (temporal); mean of the ten largest deficits 4,500-9,900 um2 in the quarters, 28,200 um2 outer temporal, 54,800
  um2 whole image with the zone. Terada 2022 (PLEX Elite 3x3, superficial, central 2 mm circle, 22 eyes): 542
  spaces per eye (473-623), mean area 1,790 um2, widths 34 and 62 um; largest space of one eye 0.017 mm2; rule
  0.03 mm2: at least half of the control eyes have none above it, about a quarter have 3 or 4. Krawitz 2018
  (AngioVue 3x3, TEN FRAMES AVERAGED, ILM to IPL+15 um, 19 eyes): mean space 5,879 um2 / 56 um at the zone's
  margin, about 1,850 um2 / 35 um from 600 um on; controls 2.09 % and 3.10 % nonperfused by its 2-SD rule.
  Schottenhamml 2016 (prototype, ALL BEDS projected, disc of 0.75 mm radius, 5 normal eyes, plot readings): ten
  largest spaces 0.027 mm2 (SD 0.007), twenty largest 0.019 mm2. Salz 2016: nothing usable. NOBODY gives the single
  largest space of a healthy eye or the width of the periarterial zone.
- MY ROUGH READING (to be checked by the judge, not trusted): a deficit of 28,000 um2 is a region beyond 30 um
  about 190 um across = a vessel-free circle of about 250 um; so the model's holes of 200-280 um in 6 mm fields
  are near what the outer temporal macula shows in real superficial slabs and above what other regions show;
  WHERE the holes lie matters. Through all beds the model's largest closed space (0.009-0.029 mm2) is at or
  below Schottenhamml's ten largest (0.027). In 3 mm fields the largest closed space of the superficial bed ALONE
  (about 0.05 mm2 in eye 6001, as delivered) is above Terada's 0.03 mm2; but the bed alone is not the device's
  slab.
- NOTE FOR THE JUDGE written 12:34: octa/round3/dead/NOTE_FROM_THE_COORDINATOR_1234.md (the checked numbers and
  what to measure in the papers' own terms, for the delivered pattern and both orders; slab against bed; graph
  against picture).
- LITERATURE LOG (doc [identifier left out], node [identifier left out], table [identifier left out].587295): Jeremic's row brought
  up to full text (.587343); new rows Krawitz .633278, Schottenhamml .634701, Terada .635872, Salz .637069. A text
  node with "marks": [{{"type": "link", "attrs": {{"href": ...}}}}] makes a link in a row inserted as inline content.

## Added 12:42 UTC, 4 Dec: check-in of 12:39

- Machine at 12:39: load 4.0, 13.8 GB memory available, 12 GB disk free; dmesg still counts THREE kills.
- Port: integrate:2 RUNNING. E34: integrate:d RUNNING. E36: dead:judge RUNNING (it has found places where the
  amended text is not the code: a strand with a free end; the record's reach_mm). E27c 193 of 275, E27d 36 of 162
  at 12:42, none failed.
- **A RENDER OF MY OWN through the instrument's newest code (worktree wt/octa_6 at 9a57784, read only):** script
  updates/instrument_try/render_one.py PREFIX PRESET OUT [SEED] (PYTHONPATH=<worktree>/src; ulimit -v 6000000;
  timeout 300; nice 15). The reference network of eye 6001 (cache capillary_reference/networks/eye6001_3mm_fovea:
  147,930 nodes, 155,275 pieces) is read through scene.legacy_network (its description has no format_version and
  no avascular_zone), the scene takes 3 s and the scan 11 s; the acquisition on that branch takes motion = 0 only
  (Acquisition(motion=0.0)). Pictures 'superficial', 'deep', 'all' of 304 x 304.
- Picture sent to the owner at 12:42: updates/instrument_eye6001_angiovue_3mm_1241.png, marked as my own quick
  render, start values, no motion, sunburst known.
- Experiment log: 'Last update' paragraph .13388 written 12:42, hash aca673ec (with the literature numbers).
- Check-in re-armed at 12:42 for 13:10 (trigger [identifier left out]).
- 12:49: MY OWN RENDERS of the hole question through the instrument (updates/instrument_try/: build_variant.py runs the
  E36 builder's frozen copy via its py.sh for the variants delivered / bed_after / bed_before; build_nfl2.py runs
  E32's copy with the mended bed, revive on or off; render_three.py and render_variants.py lay the superficial
  pictures side by side; networks in updates/instrument_try/nets/, 57 MB; nothing written into the stages' folders:
  E32's cache still has 8 eyes). (1) Eye 6908, 3 mm scan on its worst hole at (0.266, 2.95): with the old bed its
  faint parallel lines fill the picture between the arteries; in the frozen copy NO bed 0 is laid at all, so that
  picture is emptier everywhere and is no fair picture of 'bed afterwards'. (2) Eye 6005, 3 mm at the fovea, four
  variants (delivered; removal without bed, none laid; mended bed after the removal with revive off; with revive
  on): updates/instrument_try/eye6005_fovea_four.png. MY LOOK (an AI vision model's, of simulated pictures, no
  measurement): the whole scans look nearly alike; at the hole (0.614, 1.182) variants B, C, D show a dark oval
  between two arching vessels where A has faint lines; dark gaps of that size are elsewhere in all four. NOT SENT
  YET: held for the 13:10 check-in. NOTE FOR THE JUDGE (octa/round3/dead/NOTE_FROM_THE_COORDINATOR_1249.md): the tool
  only, without what I saw.
- NOBODY HAS BUILT the package's plan itself: the removal with the bound 1.0 mm AND the mended bed laid afterwards
  (E36's copy lays no bed; E32's copy has the old bound). That combination is task 52 (P1 + P2) and is what a
  judge has to see before the first data set.

## Added 12:52 UTC, 4 Dec: E37 LAUNCHED (the two mends together, both orders)

- **E37 'pattern-both-mends' (wf_9826dd29-642, task wcuequj20; script octa/tools/wf/pattern-both-mends.js; args
  octa/tools/wf/args/call_20261204T1251_pattern-both-mends.json; folder octa/round3/both/; both:combine ->
  both:judge), launched 12:51.** Why: E32 built the mended nerve-fibre bed on the old removal, E36 built the
  removal with the bound 1.0 mm with no bed at all, and E36's builder found that the ORDER of the two steps costs
  more than the bound; the package's plan (task 52: P1 + P2) has never been built, and the order was only measured
  with round 1's bed. The builder makes one copy with both mends and a switch 'after' / 'first', holds it against
  both stages, measures both orders on the shaping eyes (left on no way, taken, holes also in the papers' terms and
  for a device's superficial slab, blood, A1-A5) and writes the text of the steps and what the port needs; the
  judge tries both on fresh eyes and says which order a first data set should take. Resume after a restart:
  Workflow({scriptPath: that script, resumeFromRunId: "wf_9826dd29-642", args: <the args file's object>}).
  Dry run passed at 12:51. WHEN IT RETURNS (and E36's judge has): DECIDE order and bound as D23; then task 52.
- Experiment log: row E37 made (.306225, after E36); task 55 for it. Last numbers: H21, E37, D22.

## Added 13:13 UTC, 4 Dec: E37's BUILDER DIED of a service error; its judge works on a probe; builder launched again

- **E37, first launch (wf_9826dd29-642, task wcuequj20): both:combine FAILED at 12:57** (journal row 'failed'):
  the service refused one message of the agent ("safeguards flagged this message ... [reasoning_extraction]",
  while it read docstrings of the prototype's nfl.py; a false alarm, nothing of the task). agent() returned
  nothing and THE SCRIPT WENT ON TO THE JUDGE with an empty summary. That judge (both:judge, since 12:58, folder
  octa/round3/both/judge/) found no copy, said so, and makes A PROBE COPY OF ITS OWN (judge/proto: the frozen copy
  of the removal + the mended bed's nfl.py; switches bed0 none/before/mended, bed0_order after/first,
  bed0_in_graph stays/may_go, nfl.revive), held byte for byte against both stages on three fields, to measure both
  orders on judging eyes (it took 7113 to 7124 as fresh eyes). I LET IT RUN: that measurement is what my decision
  needs. My note to it: octa/round3/both/NOTE_FROM_THE_COORDINATOR_1312.md (go on with the probe; do not wait for
  or judge a half-built copy; the builder's copy is complete when build/design.md exists; leave 7101 to 7112).
- **E37, the builder again: wf_377949c1-365, task wx1ksexxr, launched 13:13 with args {only_build: true, notes
  (in the tool call; the eight points)}; script octa/tools/wf/pattern-both-mends.js NOW HAS a guard (an empty
  builder result stops the run) and the switch only_build; the first launch's script is kept as
  pattern-both-mends.first_launch.js.** The new builder is told to build independently of the judge's probe and
  to hold the two copies against each other afterwards. WHEN IT RETURNS: an independent judge of ITS copy in a run
  of its own (resume wf_377949c1-365 with the same notes and without only_build: the builder is then taken from
  the journal and the judge runs; tell that judge to work in octa/round3/both/judge2/ and to use eyes 7101 to
  7112).
- **A RULE FROM THIS: in my journal reader a failed agent looked like a running one.** At every check-in look for
  rows of type 'failed' (the command of 13:12 prints them). In every script written from now on: stop when a
  stage returns nothing. Scripts in flight that would go on with nothing: few-labels-equal.js and
  few-labels-draws.js (verify after an empty build), capillary-port.js (an integrator after a wave with a
  missing package), build-packages (the instrument). If one of their agents fails: stop the run (TaskStop), then
  resume it with its scriptPath, run id and args, so that the failed call runs again.

## Added 13:15 UTC, 4 Dec: check-in of 13:11; the port's wave 2 is integrated and wave 3 (the checkpoint) runs

- Machine at 13:11: load 3.4, 14.8 GB memory available, 11 GB disk free; dmesg still counts THREE kills.
- **Port (wf_1c3bab99-32e): integrate:2 DONE (wip/capillary-port at 3b16165; merges e9fa2ff, 98724dd, 2e7f42e,
  533fe45, 979d78a and three commits of the integration: the layer model, the harness, the fit of the modules);
  the suite collects 2,132 tests (not run whole: 16 files with 1,624 were; 300 by name for the conditions);
  WAVE 3 RUNNING: build:h1 and build:h2 (worktrees wt/port_h1, wt/port_h2 at 3b16165).** MY FOUR CHECKS HOLD: (a)
  layers.py computes the four answers in the prototype's order WITH the ramp of large_from_disc, held bit for
  bit by a new test, and F's substitution saves the three reference networks byte for byte as a test of the
  repository; (b) G's rule through C2's adapter, fed the prototype's draws, gives the reference networks bit for
  bit (so G returns the two joins in the order of the ends); (c) beds.GROW_NAMES has 52 names without a1 (looked
  myself); (d) decisions 7 and 8 followed. With every carried function in the prototype's place at once the
  prototype saves the three reference networks bit for bit (scratch port_w2_work, not a test of the repository).
- DECIDED BY ME at 13:14 as ENTRY 9 at the end of 9.0 (text before: capillaries_spec_v3_before_coordinator_insert_
  1314.md; note NOTE_FROM_THE_COORDINATOR_1314.md): (1) ONE ORDER OF A BOX IN THE PACKAGE, x0, x1, y0, y1: work
  package I turns Network.held, Network.holds and every box of vnv/capillary_anatomy.py in wave 4; until then a
  box handed over is turned in one named line; (2) the description of a network holds the whole anatomy of the
  node table and validate asks of anat for eye with caliber and vein_to_artery (H2 writes them; the check by
  whoever has interchange.py, else the integrator of wave 3).
- FOR THE REVIEW LIST (already in the prepared args as points; add when resuming): the fit tests do not hold the
  sign of the lean across the seam of beds and nerve_fibre; the harness reaches into three private names of
  nerve_fibre.py; port_w2_work is in no commit.
- E36: dead:judge RUNNING. E34: integrate:d RUNNING. E27c 216 of 275, E27d 59 of 162 at 13:14, none failed.
  E37: see the section of 13:13 (first launch's judge on a probe; builder again as wf_377949c1-365).
- Picture sent to the owner at 13:15: updates/instrument_eye6005_four_variants_1314.png (four variants of eye 6005
  through the instrument; my own render and look, not a measurement).
- Experiment log: 'Last update' paragraph .13388 written 13:15, hash d6359903; row E37 result paragraph .307566
  hash 9b15e905.
- Check-in re-armed at 13:15 for 13:43 (trigger [identifier left out]).

## Added 13:18 UTC, 4 Dec: E37's SECOND builder stopped by the same safeguard; no third launch

- **wf_377949c1-365 (task wx1ksexxr) FAILED at about 13:17 after 4.5 minutes (25 tool uses): both:combine was
  stopped by the service ("the model's safeguards flagged this message ... This sometimes happens with safe,
  normal conversations ... Details: [reasoning_extraction]"; request [identifier left out], message
  [identifier left out]); the script's new guard then ended the run.** The first builder was stopped the
  same way at 12:57 (request [identifier left out], message [identifier left out]). Both were
  reading the copy of the mended nerve-fibre bed at length (octa/round3/nfl2/build/proto/nfl.py, design.md,
  assemble.py) when it happened. The harness says: pass the message on to the owner, and do not do that agent's
  work in this conversation. So: I DO NOT START A THIRD BUILDER, I do not read those files at length myself, and I
  do not change the model of an agent to get past it without the owner.
- THE OTHER WAY, which is already running: the judge of the first launch (wf_9826dd29-642, both:judge, alive at
  13:18; it read the head and the interfaces of nfl.py and diffs, and was not stopped) has the only copy with both
  mends (octa/round3/both/judge/proto) and measures both orders on twelve eyes (queue 1 since 13:15: 7113-7118,
  6701, 6702, 6801-6804; orders A, F and a third setting G). MY NOTE octa/round3/both/NOTE_FROM_THE_COORDINATOR_
  1318.md: no copy will come; go on; after the measurements write the text of the steps from its code
  (judge/spec_steps_probe.md) and what the port needs; keep the copy and its scripts.
- WHAT IS THEN STILL MISSING: an independent check of the probe copy and its numbers. Plan it as a check that
  reads the probe's own files and the DIFFS against the two stages, builds fields and measures; if a checker is
  stopped by the same safeguard, say so and decide with what there is. FOR THE PORT LATER (task 52, P2): a
  builder that carries the mended bed into the package reads the same nfl.py; if it is stopped as well, that
  step needs the owner (another model, or the bed stays out of the first data set).
- A QUESTION FOR THE OWNER to add to the log's list (eleventh): the two stops, and whether they want that step
  tried with another model.
- 13:19: experiment log: row E37 result paragraph .307566 hash b1a9f13d (the two stops, no third builder, the probe
  is the only copy); AN ELEVENTH QUESTION FOR THE OWNER (paragraph .310692 after the tenth .277944; the questions
  after the eighth are plain paragraphs, not list items): the two stops and whether to try that step with another
  model; 'Last update' paragraph .13388 hash c684a4d6 (its head says 13:20; the clock read 13:19:31 when I checked).
- 13:19: the head of 'Last update' corrected to 13:19 (I had written 13:20 without the clock: the rule again);
  paragraph .13388 hash b63dcffc. The stored check-in for 13:43 still names hash d6359903 and a running second
  builder: this section is newer.

## Added 14:01 UTC, 4 Dec: check-in of 13:44; THE WORKER OF THE SESSION WAS RESTARTED AT ABOUT 13:54 AND CUT ALL SIX RUNS; all six are at work again

- WHAT HAPPENED: a system note at about 13:54 said the container was restarted and six workflow tasks were stopped
  (and one background job of E37's judge, task b4w5eopib). THE MACHINE STAYED UP (uptime 12:56 h): every detached
  queue went on by itself (E27c's fe_turns.py pid 23169; E27d's dr_queue.py pid 21131; E36 judge's chain3.sh/qB.sh
  pids 3346/7998; E37 judge's q1/q2/q3/q5.sh pids 15391/15393/15395/17446). Only the agents were gone. Nothing on
  disk was lost. dmesg kill count still 3.
- RELAUNCHED (13:59 to 14:00), each checked in its journal: it started exactly its interrupted agents again, earlier
  stages from the journal. NEW TASK IDS (run ids unchanged but for E37):
  - Port E29: wf_1c3bab99-32e, task wxdhc4z9s; scriptPath octa/tools/wf/capillary-port.js, args
    {"only_waves": true, "last_wave": "3"} (as before). build:h1 and build:h2 started again. Their worktrees held
    work that is not committed (h1: retina/places.py + tests new; h2: retina/capillaries.py + tests new, conftest
    changed). ENTRY 10 at the end of 9.0 of the capillary specification (13:58) and
    octa/design/v3/NOTE_FROM_THE_COORDINATOR_1357.md say: you are the second at this work; go on from what is
    there; reset, stash, clean nothing. Backup capillaries_spec_v3_before_coordinator_insert_1357.md.
    AT THE CHECKPOINT: resume with the object of args/prepared_capillary-port_after_checkpoint.json as before.
  - E34: wf_0f7ef822-0fd, task wyxkga3d2; scriptPath octa/tools/wf/instrument-stage2.js, no args. build:7b and
    build:10 started again; their worktrees held work that is not committed (7b: acquire.py and its tests, +1,708
    -244 lines; 10: octa/dataset.py new, tests/octa_helpers.py changed). The same rule is at the head of 10.2 of the
    instrument specification ('Written at 13:58 UTC: a builder that finds work in its worktree') with a pointer at
    the top of the entries 7 and 10. Backup instrument_spec_v3_before_coordinator_insert_1357.md.
  - E27c: wf_d7c79108-33c, task w13g31w1l; scriptPath octa/tools/wf/resume-few-labels-equal.js (the script with
    its launch args written in by embed_args.py from args/wrapped_call_20261204T0740_few-labels-equal.json; resume
    with NO args). equal:build started again; note octa/eval/few_equal/NOTE_FROM_THE_COORDINATOR_1357.md (the queue
    runs; no second queue; the addendum is not written again). 244 of 275 records at 13:57.
  - E36: wf_29be3d97-221, task wp7q04esd; scriptPath octa/tools/wf/resume-pattern-dead-patches.js (args written
    in; NO args). dead:mend from the journal, dead:judge started again; note
    octa/round3/dead/NOTE_FROM_THE_COORDINATOR_1357.md (read judge/log.md; the queue runs).
  - E27d: wf_c70a0728-f70, task wz3h2allm; scriptPath octa/tools/wf/resume-few-labels-draws.js (args written in;
    NO args). draws:build started again; note octa/eval/draws/NOTE_FROM_THE_COORDINATOR_1357.md. 83 of 162
    records at 13:57.
  - E37: A NEW RUN, wf_8602ea17-145, task w8a8d8avr (launched 14:00): scriptPath
    octa/tools/wf/launch-pattern-both-mends-judge.js = pattern-both-mends.judge_only.js with the launch args
    written in. ONE stage, both:judge, NO builder (a resume of wf_9826dd29-642 would have started the stopped
    builder a third time: its first call is the failed one). The judge's task was rewritten for what is true:
    second agent of the stage, the probe copy in octa/round3/both/judge/proto is inherited, it is not independent
    of the probe and says so. Note octa/round3/both/NOTE_FROM_THE_COORDINATOR_1357.md. To resume after another
    restart: Workflow({scriptPath: that file, resumeFromRunId: "wf_8602ea17-145"}) (it starts the judge again).
  IF THE WORKER RESTARTS AGAIN: the same six calls (scriptPath + resumeFromRunId as listed here), after a look at
  ps for the queues; write a new note only if something changed.
- CHECK-IN OF 13:44 (before the restart): E34 integrate:d DONE (wip/octa-instrument at 663b0c3: 6, 7a, 8a, 11a
  merged; labels switched on with the real composition; 1,690 tests of the instrument files and packaging, engine,
  network, dataset pass; the suite collects 2,779; floaters refused above 1,000; labels refuse by
  compose._MOST_SIGMA_PX). Wave e: build:7b, build:10. Port: build:h1, build:h2. E36 dead:judge, E37 probe judge,
  E27c 237 of 275 and E27d 76 of 162 at 13:44.
- MY DECISIONS ON integrate:d's POINTS are in the instrument specification, head of 10.2, 'Decided at 13:58 UTC,
  after the wave of packages 6, 7a, 8a and 11a was integrated' (seven points: the labels' bound stands; what
  visible_<slab> is and is not, with the wording for 8b; the ridge of a capillary stays as written, a limit with
  numbers; the tail by calibre; the removal as an event of a scan; start values that drop capillaries; the preset
  that blurs to one grey).
- A MEASUREMENT OF MINE at 13:50 (numbers only, nothing written but this): the hand-drawn labels of ROSE-1, training
  part proper (pictures 01 to 25): superficial labels mark 19.7 % of the pixels (SD 2.8, [Left out of this copy: two numbers of single pictures of ROSE-1.]), thick
  15.6 %, thin 8.2 %, deep centre lines 0.9 %, superficial+deep 20.0 % (Ma et al. 2021). The instrument's
  visible_superficial on the reference network of eye 6001 (angiovue_3mm, start values): 71.6 %; visible_deep 66.6 %;
  lumen at half a pixel or more 38.1 % and 32.1 %; centre lines 29.1 % and 28.8 %. So 'visible' is no grader's
  drawing: point 2 of the decision; first targets for the fit (E30).
- PICTURE SENT 13:53: updates/instrument_labels_eye6001_1353.png (pictures and labels of one simulated scan; made by
  updates/instrument_try/render_labels.py + draw_labels_panel.py on wt/octa_base).
- NOT DONE YET at 14:01: the experiment log's 'Last update' (.13388, hash b63dcffc) and the re-arming of the check-in.
- Check-in re-armed at 14:01 for 14:29 (trigger [identifier left out]).
- 14:02: experiment log written: 'Last update' .13388 hash 6374c449 (head says 14:02); E37 result paragraph .307566 hash 8090e784. Rows E34, E36 not touched (E34's news is in the head paragraph only: update its row when wave e is integrated).
- 14:03: the journal reader is now a file: /opt/vev/bin/python -I octa/tools/journal_state.py wf_1c3bab99-32e wf_0f7ef822-0fd wf_d7c79108-33c wf_29be3d97-221 wf_c70a0728-f70 wf_8602ea17-145 (it shows 'cut' for agents that a restart superseded, 'failed' for agents that ended on an error, 'running' for the live ones). At 14:02 all six had their stage running and no 'failed' row (the old E37 run wf_9826dd29-642 is dead: do not resume it).
- 14:04: MEASURED with the harness's loaders, training parts only (numbers, nothing written): share of marked pixels: ROSE-1 superficial 19.8 % (SD 2.8; icon region left out), thick 15.7 %, deep 3.6 % AFTER the harness's 3x3 widening (0.9 % as drawn), superficial+deep 20.1 %; Edinburgh regions 1-21 (91 x 91 px) 43.4 % (SD 8.9, 20.9 to 52.3); OCTA-500 3 mm large vessels, eyes 10301-10440, 6.6 % (SD 0.9, 4.6 to 8.6). Added to point 2 of the 13:58 decision in the instrument specification. FOR E30: first targets of the policies; the two capillary label sets differ by a factor of two.

## Added 14:32 UTC, 4 Dec: check-in of 14:29

- Machine at 14:29: load 4.5, 12 GB memory available, DISK 9.4 GB free (11 GB at 13:44: port_h2_work/ grew to
  1.2 GB of a builder's test networks), kills 3. One renice pass. RULE FOR THE DISK from now: below 8.5 GB free,
  delete octa/data/ut_fsocta/raw first (1.1 GB, a public archive whose needed part is unpacked), then
  octa/data/drac2022/unpacked (1.1 GB, public, diseased eyes, not used now), each with a note in octa/data/_logs/.
- Journals at 14:29 (octa/tools/journal_state.py): all six runs have their stage running, none failed: port
  build:h1, build:h2; E34 build:7b (a pytest of tests/test_octa_acquire.py was running; its worktree now has five
  changed files), build:10; E27c equal:build; E36 dead:judge (a new queue qB.sh 6921 6922 since 14:11); E27d
  draws:build; E37 both:judge (queues q1-q3, q5 alive). The worktrees kept their earlier work: nobody reset.
- **E27c: ITS QUEUE ENDED at 14:25:51 with 260 of 275 records** (the budget of time ended, as its fixed rules say;
  the builder's log: no job failed and none gave way; the block of 15 that did not run is named in the answer).
  The second builder makes the tables and the answer; then equal:verify. No reading before the check.
- E27d: 104 of 162 records at 14:29; its queue has the core to itself now.
- NEW at 14:30 (mine): octa/updates/instrument_try/label_shares.py runs the instrument's labels on the eight
  reference networks 6001-6008 (3 mm, angiovue_3mm, one scan each; background task b7esxu9dm; JSON
  updates/instrument_try/label_shares_angiovue_3mm.json). Per-picture shares of the real training parts:
  octa/restricted/_label_shares/real_label_shares_training_parts.json (numbers only). Chart script
  updates/label_shares_chart.py REAL_JSON SIMULATED_JSON OUT (two colours validated). To send when drawn and
  looked at.
- Check-in re-armed at 14:32 for 15:00 (trigger [identifier left out]).
- 14:37: label shares of EIGHT simulated eyes (6001-6008, angiovue_3mm, one scan each, start values; updates/instrument_try/label_shares_angiovue_3mm.json): visible_superficial mean 64.3 % (60.5 to 71.6; eye 6001 the highest), lumen at half a pixel or more 33.8 %, centre lines 26.3 %. Added to point 2 of the 13:58 decision in the instrument specification. CHART SENT 14:36: updates/label_shares_chart_1436.png (real training parts in blue, simulated in orange; numbers only of ROSE). MY 13:53 CAPTION said 72 % for eye 6001: true of that eye, the highest of eight; said so in the 14:36 caption.
- 14:38: experiment log written: 'Last update' .13388 hash 07734031 (head says 14:37): the restart, the label shares of three real sets and eight simulated eyes with the two readings, E27c's queue ended (260 of 275), E27d 104 of 162, disk 9.4 GB. E37 result paragraph .307566 hash 8090e784 (unchanged since 14:02).
- 14:38: **E27c equal:build RETURNED (about 14:35); equal:verify RUNNING.** The builder's account is UNVERIFIED until
  the check: 243 of 270 planned trainings + 17 readings (180.2 min of jobs, budget 180; 0 failed); 75 of 75 cells
  shared with the first test are its records again; two computations agree with the tables. ITS READING BY THE
  RULE (OCTA-500, both arms at the same rate): with ONE label every pre-trained start helps (the lumen-label set
  +2.8/+3.1 points at 0.002, +4.2/+4.3 at 0.0003; random curves +2.0 to +2.6); with FIVE the three simulators
  help, random curves 'depends on the training'; with TWENTY nothing at 0.002, 'depends on the rate' for the
  lumen-label set and Kreitner. No pair of sets reads 'a better start' at any k (one draw of each set). The rate
  alone is worth +1.7/+1.1/+1.0 points to scratch at k = 1/5/20, so the first test's unequal differences held a
  rate effect of that size, and its gains at k = 1 and 5 hold at equal rates. DESCRIPTION beyond the rule: at
  0.002 most of what pre-training gives is also had from random curves; the project's eyes stand apart before
  any label (0.874/0.876 against 0.787/0.790 for the earlier simulator); scratch at 0.0003 is not trained out
  (end loss 0.80/0.76/0.57 against 0.25/0.25/0.20), which stands beside every 'up at 0.0003 only'. CUT by the
  budget: scratch at 0.0003 with one label on Giarratano and the four starts at 0.0003 with one label on ROSE-1
  superficial and Giarratano (so Giarratano's +5.8/+5.9 of the first test is still not measured at equal rates).
  A SLIP it reports: three records with test-part scores opened at 14:07, steps/rate/time/seed/date printed, no
  score read: item 11 of octa/eval/FOR_THE_FINAL_COMPARISON.md (added 14:38).
  WHEN THE CHECK IS BACK: rows E27c, H19, H20; a chart; the owner's paragraph; then E35's design with E27d.

## Added 15:01 UTC, 4 Dec: check-in of 15:00

- Machine at 15:00: load 5.4 (four builders' tests, two judges' queues, one training), 13 GB memory available,
  disk 9.6 GB free (the E37 judge cleared test networks: octa/round3/both 304 -> 102 MB), kills 3. One renice pass.
- Journals at 15:00: all six runs have their stage running, none failed, nothing returned since 14:38: port
  build:h1 (tests of places running), build:h2 (tests of capillaries running; a new test file
  tests/test_retina_capillaries_rules.py); E34 build:7b (six changed files, mutants in octa_7b_work/second),
  build:10 (setup.py, octa/__init__.py, helpers, dataset.py); E27c equal:verify; E36 dead:judge; E27d
  draws:build, 136 of 162 records; E37 both:judge.
- Nothing new to show: no picture at this check-in (last: the chart of label shares, 14:36).
- Check-in re-armed at 15:00 for 15:28 (trigger [identifier left out]).
- 15:03: **THE CHECK OF E37's PROBE IS PREPARED, NOT LAUNCHED:** octa/tools/wf/pattern-both-mends-check.js (dry run
  passes; two checkers side by side, each trying to refute: check:copy-and-rules in octa/round3/both/check_copy/,
  check:numbers in octa/round3/both/check_numbers/; args {scratch, judged: <the judging stage's returned summary>,
  notes}). It tells both NOT to open the mended bed's nfl.py, design.md, assemble.py (nor the probe's copies) at
  length: a hard limit that is not worked past; a refusal is written down and returned. LAUNCH WHEN both:judge
  (wf_8602ea17-145) HAS RETURNED: write {"args": {"scratch": ..., "judged": <its result>, "notes": ...}} to
  args/, embed with embed_args.py, launch the embedded copy. The judge's draft (findings_parts/, 15:00) says:
  ORDER AFTER (A: removal with bound 1.0 and no bed in its graph, then the pattern's ties, then the mended bed,
  revive off) for a first data set of macular fields, with faults to be told to users (capillary-free patches up
  to 0.3 mm in the superficial bed 1.5 to 3 mm from the fovea; do not read the outer ring of a 6 mm field for
  nonperfusion; nothing at the nerve head); F (bed stays in the graph) breaks rule A4; G (bed's pieces may go)
  keeps the look but 37 to 46 % of what it keeps all but stands and hangs on the bed's links. Its section 7
  lists what a check should look at first: that list is in the checkers' tasks.

## Added 15:08 UTC, 4 Dec: E37's judging stage RETURNED (15:06); the check from outside is LAUNCHED (15:08)

- **E37 both:judge (wf_8602ea17-145, task w8a8d8avr) DONE at 15:06.** Its whole result is saved as
  octa/round3/both/judge_result_from_journal.json; findings octa/round3/both/judge/findings.md; the text of the
  steps judge/spec_steps_probe.md (with an addendum, items 9 to 13); the probe judge/proto; folder 88 MB.
  ITS READING (not independent of the probe; says so): **ORDER AFTER (A)** for a first data set of macular fields
  = the plan so far: removal with bound 1.0 mm and no bed in its graph, the pattern's ties, the mended bed with
  revive off. 'yes with named faults to be told to users'. Eleven eyes that no rule was shaped on (6701, 6702,
  6801, 6803, 6928; 7113-7118), 154 networks.
  - A keeps A4 in every field (0 on no way, 0 blind ends, 0 islands, 0 bare tips in macular fields); A1 54
    comparisons + 6 cut fields without a difference; A2 same bytes; under 1 GB; 6 mm field 34 s.
  - A's cost: per 6 mm field 15.4 mm of superficial bed (10.4 to 21.5; 1.3 %) in 32 parts and 12.3 mm of bed 0;
    per 3 mm field 5.3 mm in 12 parts, none wider than 0.45 mm; NONE within 1 mm of the fovea. Largest circle of
    the superficial bed alone: A 270 um (208-311), delivered 226 (200-276), order first 224 (208-257). Slab drawn
    mask, spaces above 0.03 mm2 per 6 mm field: A 11.8, delivered 7.4, first 7.8. By the papers' own measures in
    their own regions the holes of every state are of the size and number of healthy eyes or smaller.
  - F (bed laid first and staying in the graph) BREAKS A4: islands of the bed in eyes 6803, 6928, 6702; a bare
    venule end in 6701. Fault A: never F.
  - G (bed first, its pieces may go) keeps the rules in the fields built (fewer) and the delivered look, but 37 to
    43 % of the kept length lies in parts below a tenth of their bed's mean speed, 613 of 626 kept parts have a
    link of the bed, 28 to 37 % of the length hangs on links alone; the bed takes 23 to 59 terminals before the
    pattern can (decision 4 open; variant H on two fields); names and record stale after the removal.
  - No reach proven as a sum for either order at halo 1.0 (the bound equals the halo); measured only.
  - FOR THE PORT (its section 6): the removal hands on 'left standing' per piece; the bed is handed what stands
    on a way AFTER the removal and the pattern's ties; with the bound 1.0 the bed needs no list of dead pieces;
    the bed's links carry the label 'between beds'; reference networks: every field changes.
- **THE CHECK FROM OUTSIDE: wf_fd6d8753-832, task wd3sl1101, launched 15:08.** scriptPath
  octa/tools/wf/launch-pattern-both-mends-check.js (= pattern-both-mends-check.js with the args of
  args/call_20261204T1507_pattern-both-mends-check.json written in; resume after a restart with that scriptPath
  and resumeFromRunId "wf_fd6d8753-832", no args). Two checkers side by side: check:copy-and-rules
  (octa/round3/both/check_copy/) and check:numbers (octa/round3/both/check_numbers/); each tries to refute, with
  code of its own, on eyes the stage did not build (7119-7124 fresh; 6929-6936, 6802, 6804); about ninety
  minutes asked. HARD LIMIT in their task: the mended bed's nfl.py, design.md, assemble.py (and the probe's
  copies) are not opened at length; a refusal is written down and returned, not worked past. The script returns
  {copy, numbers, missing}: read 'missing' first.
- WHEN THE CHECK AND E36's JUDGE ARE BACK: decide D23 (order A unless the check refutes; bound 1.0; the faults
  told to users; the root goes to work package K), write it into the capillary specification (entry 11 of 9.0)
  and into args.resume_notes for integrate:4 of the port; task 52.
- 15:10: experiment log written: 'Last update' .13388 hash 5f69084d (head says 15:09); row E37: status paragraph
  .306232 hash 2fc6e753 ('judged on a copy that the judging stage made itself; a check from outside is running'),
  result paragraph .307566 hash d43edfff (the stage's findings in five points; the check; D23 to follow).
- PICTURE SENT 15:08: updates/e37_worst_hole_eye6803_1508.png (the judging stage's drawing of the worst hole under
  order A beside the delivered pattern and order first; said: a drawing by the stage, not an instrument picture).
  Sent today: 11:08, 11:21, 11:39, 12:10, 12:42, 13:15, 13:53, 14:36, 15:08.
- RUNS NOW (seven): port wf_1c3bab99-32e (wxdhc4z9s); E34 wf_0f7ef822-0fd (wyxkga3d2); E27c wf_d7c79108-33c
  (w13g31w1l; verify); E36 wf_29be3d97-221 (wp7q04esd; judge); E27d wf_c70a0728-f70 (wz3h2allm); E37 CHECK
  wf_fd6d8753-832 (wd3sl1101). E37's judging run wf_8602ea17-145 is DONE.
  Journal reader: /opt/vev/bin/python -I octa/tools/journal_state.py wf_1c3bab99-32e wf_0f7ef822-0fd
  wf_d7c79108-33c wf_29be3d97-221 wf_c70a0728-f70 wf_fd6d8753-832

[a passage on a matter that is no part of this work is left out]

## Added 15:29 UTC, 4 Dec: check-in of 15:28

- Machine at 15:28: load 8.1 (one training at nice 5; tests of h1, h2 and 7b; a field build of the E37 copy
  checker), 13 GB memory available, disk 9.1 GB free (octa/round3/both 544 MB: the two checkers' fields),
  kills 3. One renice pass. Nothing heavy of mine started.
[a passage on a matter that is no part of this work is left out]
- No picture at this check-in (last: 15:08).
- Check-in re-armed at 15:29 for 15:57 (trigger [identifier left out]).

## Added 15:33 UTC, 4 Dec: E27c RETURNED WITH ITS CHECK (15:30): 'the reading stands with limits'

- wf_d7c79108-33c (task w13g31w1l) DONE: equal:build and equal:verify. The check's whole result:
  octa/eval/few_equal/verify_result_from_journal.json; its log octa/eval/few_equal/verify/log.md; the answer
  octa/eval/few_equal/build/answer.md; tables build/results.md, results.json; 260 records in build/runs/.
- WHAT STANDS (OCTA-500 3 mm, the one clean validation part; a network of 118,305 parameters; three draws):
  pre-trained on this project's simulated eyes and then given ONE or FIVE real labelled images, the network ends
  1.5 to 4 points of Dice above training from scratch AT THE SAME RATE, at either rate, for both label kinds and
  both pre-trainings (lumen labels: +2.9 at 0.002 and +4.2 at 0.0003 with one; +2.2 and +2.8 with five). The first
  test's gains were not made by its unequal rates. With TWENTY: +0.7 at 0.002 (under the floor), +1.3 at 0.0003
  (against a from-scratch arm that is not trained out). By the rule fixed before the first test: a saving of
  training time. NOT SHOWN to belong to the project's eyes: Kreitner's simulator is as good to about a point;
  random curves give +2.3 at 0.002 with one label. Before any label: 87.4/87.6 (lumen labels) against 78.7/79.0
  (Kreitner), 82.5 (Kreitner with stroke labels), 60.4/58.7 (curves). ROSE-1 superficial: no difference shown
  once rates are equal (the harm of the first test was mostly its rate). Giarratano: only at the slow rate, in the
  two draws whose training regions hold more vessel than the validation regions.
- FAULTS it names (B): agreements counted as independent although three from-scratch runs carry every comparison;
  'no start differs' where the rule says 'no difference shown'; Giarratano's 'low rate protects' without the
  labelled share. (C): sizes at 0.0003 hold a threshold of the unfinished arm; three dates of the list of changes;
  a criterion written after the numbers (the cautious one); the slip cannot be confirmed beyond the builder's word.
- FOR_THE_FINAL_COMPARISON.md: items 12 to 14 added at 15:33.
- CHART SENT 15:33: updates/few_equal_chart_1533.png (script updates/few_equal_chart.py RUNS_DIR OUT; my numbers
  from the records agree with the check's). Sent today: 11:08, 11:21, 11:39, 12:10, 12:42, 13:15, 13:53, 14:36,
  15:08, 15:33.
- STILL TO DO for E27c at 15:33: log rows E27c, H19, H20; task 50. THEN E35's design waits for E27d (its queue had
  158 of 162 at 15:28).
[a passage on a matter that is no part of this work is left out]

## Added 15:58 UTC, 4 Dec: check-in of 15:57

- Machine at 15:57: load 7.0, 12 GB memory available, disk 9.4 GB free, kills 3. One renice pass.
[a passage on a matter that is no part of this work is left out]
- No picture at this check-in (last: 15:33).
- Check-in re-armed at 15:58 for 16:26 (trigger [identifier left out]).

[a passage on a matter that is no part of this work is left out]

## Added 16:05 UTC, 4 Dec: E36 RETURNED WITH ITS JUDGE (16:04): 'fit to carry over into the port, with the faults named'

- wf_29be3d97-221 (task wp7q04esd) DONE. The judge's whole result: octa/round3/dead/judge_result_from_journal.json;
  findings octa/round3/dead/judge/findings.md; table of text against code judge/work/text_table.md.
- 22 judging eyes (6701, 6702, 6801-6804, 6921-6936), 177 builds of the frozen copy. BEFORE the mend 7 of 22 eyes
  hold vessels on no way in a field proper (12 / 132 / 256 vessels at 3 / 4 / 6 mm; three islands; four parts
  hang on places of drawn veins only: a kind the builder's cases did not have). AFTER: 0 / 0 / 0 in 86 fields;
  nothing on no way in what any build saves. A1: 105 comparisons, 11,191,791 pieces, 0 different. A2 kept. A3
  kept at halo 1.0 with no room (the sum rests on a pad of 0.08 mm that the text does not name). A5 kept.
- FOUR THINGS FOR THE PORT (they go into D23 / entry 11 of 9.0 with the order):
  1. THE RECORD IS READ: a field whose record says that something on no way is left in what is saved is REFUSED
     (widest branch seen 0.760 mm in macular fields, 0.879 mm at the nasal edge of the fine tissue; 1.51 mm exists
     at the temporal rim, eye 6922; check_field does not test the halo).
  2. The step says 'applied once', and that what is left can be narrower than the bound (asked again the rule
     takes all it left; 'until nothing goes' is another rule that needs a halo of two bounds).
  3. The amended sentence about the strand with a free end goes back to version 3's wording; test 31 gets a graph
     that tells the two readings apart (in the code a node with one piece is a junction).
  4. The record: reach_mm 1.0, the widest branch taken out, place and width of what is left; prune_reach above
     the halo refused. NAMES: the text's prune_reach (1.0) is the copy's dead_wide_reach; the copy's prune_reach
     (0.5) is the text's prune_small. The function of 9.2 returns no width per strand, which the port's note
     asks to count from.
- BUILDER'S CLAIMS NOT REPRODUCED: 'from 0.75 mm on nothing is left' (0.760 and 0.879 exist); 'largest hole is the
  bound's in no eye' (2 of 8); 'nothing added' (three ties of bare tips in 2 eyes); the A3 numbers at halo 0.5 and
  0.8. Its cause (the sleeves) and its candidate (c) were not checked by the judge.
- ORDER: both built with ROUND 1's bed on 8 eyes: order B keeps the parts at 0.51 of the bed's mean speed, half the
  length below a tenth. Its reading: order A; 3 mm fields first (cost 0.3 % of the superficial bed), 6 mm (1.3 %)
  with the holes named. Agrees with E37's judging stage.
- Also found: the prototype stops with a numpy error (zero-size array) on a 1.5 mm field beyond the finely meshed
  tissue instead of refusing: for the port's refusals (fields outside the fine tissue).
- Experiment log written at 16:05: head .13388 hash 63523d3d; row E36 status .278739 hash 2f592532, result .279902
  hash 7293e8bd.
- D23 WAITS ONLY FOR THE CHECK OF E37's COPY (wf_fd6d8753-832).

## Added 16:06 UTC, 4 Dec: the FIRST of the two checkers of E37's copy is back

- **E37 check:copy-and-rules RETURNED (about 16:04): 'nothing found against' order A.** Whole result:
  octa/round3/both/check_copy_result_from_journal.json; findings octa/round3/both/check_copy/findings.md (13 MB
  folder). Code of its own throughout (cc_*.py), eyes no stage had built with the probe (6929-6934, 6802, 6804,
  7122 and others). NOTHING REFUSED OR STOPPED by the service; the hard limit on the three files was kept.
  - The probe's own lines (grow.py 2, beds.py 4 parameters, field.py 18, wire.py 53) are right, each by a test
    that would fail otherwise; assemble.py is the clean three-way merge; nfl.py and hashing.py are the mended
    bed's bytes. Switched to each of the three stages it gives their networks again on six fields not used
    before.
  - Order A: A4 in 15 fields of nine eyes (0 on no way, 0 blind ends, 0 islands, 0 bare tips; nothing dead in the
    built boxes); A1 in eight pairs (930,882 pieces, none different); A2 five processes. THE CONSTRUCTED CASE
    (dead only because the box ends, now that bound = halo): searched with 384 cuts through three eyes and NOT
    FOUND: the deepest such part stops 0.39 mm outside what the smaller field would save (superficial bed 0.57);
    two fields built at the worst places save the same tissue. A measurement, not a bound.
  - F breaks A4 as the stage says (same islands and bare tip by its own counters; sharper: those parts lay on no
    way already when the bed laid them). G takes exactly what F leaves.
  - FAULTS FOR THE PORT: (B) a dead part wider than 1.0 mm is left and flagged, the bed with revive off avoids it,
    and NOTHING REFUSES OR MARKS the field: refuse or mark it, and test on a graph drawn by hand in which a cut
    leaves a branch wider than the bound; (B) the reach is measured, not bounded (halo 1.0 holds by about 0.3 mm
    on three eyes): keep the test 'the same field with a halo of 1.5 mm saves the same tissue'; (B) the text of
    the steps (judge/spec_steps_probe.md) says less than the call about what the bed is handed and hands back,
    and leaves out the second case of 'dead only because the box ends': AMEND IT BY SECTION 5 OF
    check_copy/findings.md BEFORE A BUILDER USES IT; (C) the column 'link' changes with the halo: compare
    reference networks by bytes only at the same halo and leave 'link' out of comparisons of tissue; (C) two
    per-piece arrays (bed0_made, mended) are not kept in step under A; (C) the record says reach_mm 0.5 where 1.0
    decides; (C) 'on a way' lets a way pass through a place on a drawn vessel (873 pieces of one 3 mm field carry
    no current with every arterial place at one pressure: for the plan of the blood solve).
- check:numbers still running at 16:06.
[a passage on a matter that is no part of this work is left out]

## 16:30 UTC, 4 December: E37 closed (D23 written)
- **E37 check (wf_fd6d8753-832, task wd3sl1101) RETURNED, missing []**. Second checker (the numbers; 46 builds of
  its own on six judging eyes the stage had not built; result saved octa/round3/both/check_numbers_result_from_journal.json,
  findings octa/round3/both/check_numbers/findings.md): "Order after (A) can be decided on these numbers", nothing
  found against it. What it changes: A costs 12.4 mm of superficial bed per 6 mm field (1.10 %; the stage 15.4,
  1.29 %); largest hole 302 um (255 to 353) under A against 240 delivered; 'NONE within 1 mm of the fovea' is FALSE
  (eye 6930: 0.54 mm at 0.89 to 0.93 mm); order first does NOT keep the delivered look in a slab (7.7 / 10.8 / 14.2
  spaces D / G / A; most of G's surplus is the mended bed itself, ring 1.5 to 3 mm: 3.0 / 5.7 / 8.0); slow blood
  under G stands (49 % and 54 % below a tenth, the bed 16 %); 'a third on links alone' does not stand (7 %; 39 % sit
  on a drawn vessel, mostly a venule with a drain and no feed of its own); slab counts hang on the cut (10 um
  higher: 27.0 / 32.3 / 29.2); the second judge's solve forces demand through arterial roots (up to 538 and
  888 mmHg); 3 mm blood numbers hang on the edge.
- **D23 WRITTEN at 16:24 as entry 11 of 9.0 of capillaries_spec_v3.md** (backup capillaries_spec_v3_before_D23_1624.md):
  order A, bound 1.0 mm applied once, refusal of a field with a piece left standing in or within 0.84 mm of what
  is saved, text of the steps = spec_steps_probe.md amended by section 5 of check_copy/findings.md, what users are
  told ('little and rarely within 1 mm'; count on all 22 judging eyes before the text is fixed), the root is two
  things (for the work after the port, NOT for work package K of the port), a slab is a cut and a mask (6 mm fields
  to be looked at in a slab against real ones before a data set: E30), blood at the edge and at the roots.
  D23_draft.md is superseded by the entry.
- **Port's prepared args now hold resume_notes {"integrate:4": ...}** (args/prepared_capillary-port_after_checkpoint.json):
  the integrator of wave 4 reports the solve's treatment of arterial roots and the pressures there on a 6 mm field;
  entry 11 is not built in wave 4. Dry run with these args at 16:30: runs through to 'checked'.
[a passage on a matter that is no part of this work is left out]
- State at 16:27: port build:h1, build:h2 running; E34 build:7b and build:10 RETURNED, integrate:e running; E27d
  draws:verify running; no 'failed' row. Load 2.0, 13 GB available, 9.3 GB disk free, kill count 3. One renice pass.
- The 16:26 check-in ([identifier left out]) was due while this turn ran: when it arrives, re-arm (~27 min).
[a passage on a matter that is no part of this work is left out]
- 16:34: PORT build:h2 RETURNED at about 16:30 (wip/port-h2 at 5759c5e; capillaries.py 1,892 lines; 74 cases pass on an
  overlay with H1's places.py snapshot of 14:14:57; the whole suite not run; 26 deliberate faults all found; saved
  port_h2_result_from_journal.json in the scratchpad). PASSED ON (for entry 12 of 9.0 before wave 4): L's
  without_a_way finds false parts where the border cuts a vessel at a junction (for I, before H9 as counts); test 61
  cannot hold as worded: a subclass with bed_length 0 in a disc THINS the deep bed (23 to 48 % left), it does not
  clear it -> reword the sentence of 1.1 / CLAUDE.md / docs (and ask whether bed_present clears it: a disease
  module will need a region without capillaries); M re-pins test 58 (THE_SMALL_FIELD: seed 12, 1.5 mm at
  (0.6137, -0.4051)); K builds flow; interchange.validate does not yet ask for anat.eye (integrator of wave 3);
  near_fovea and large_from_disc 0.3 make a 6 mm field differ from the prototype in 187 of 443,786 nodes near the
  disc (with large_from_disc 0 the stages are the prototype's on four more fields); fixture eye is seed 12 (seed
  11's ring chain has 173 nodes and leaves the ring role on 18 other capillaries). build:h1 still running.
- 16:34: picture sent 16:34: updates/e37_check_orders_1633.png (chart script updates/e37_check_chart.py; three states
  on the checker's six eyes: largest circle 240 / 264 / 302 um, slab spaces 7.7 / 10.8 / 14.2).
- 16:34: the 16:26 check-in had fired (run_once_fired) while the turn ran; NEXT CHECK-IN ARMED FOR 17:02 UTC:
  [identifier left out]. If the queued 16:26 message arrives first: state only, arm nothing more.
- 16:36: **ENTRY 12 of 9.0 WRITTEN (16:36)** in capillaries_spec_v3.md (backup capillaries_spec_v3_before_entry12_1636.md):
  decisions on H2's departures (accepted as built; test 61: a subclass THINS a bed, the sentence of 1.1 and risk 17
  reworded in place, a region without capillaries is work after the port, the integrator of wave 3 tries bed_present
  once; text amended to the code: 10.69 um, test 60 at the nerve head; for wave 4: K flow, M re-pins the small field,
  I mends without_a_way; for the integrator of wave 3: validate asks for anat.eye, import sets, bed_params refusal;
  for the documents: near_fovea / large_from_disc, the ring role in eyes with a short chain). H1's points are added
  below it when H1 returns. AFTER THE CHECKPOINT (not before): the count on all 22 judging eyes of what order A takes
  within 1 mm of the fovea (D23 f), with the second checker's code as it is (check_numbers/code/cn_take.py), as a
  small run at nice 15.
- E34 build:7b (wip/octa-7b at 542968e, 1,554 tests of the instrument pass) and build:10 (wip/octa-10 at 0beb4a8,
  129 cases) READ (saved octa_wip_octa-7b_result_from_journal.json, octa_wip_octa-10_result_from_journal.json in the
  scratchpad). For 10.2 of the instrument specification WHEN integrate:e RETURNS: slab bounds stay those of the
  A-scan where it stands (not of the displaced B-scan: >5 um at 10 % of places over the longest displacement) =
  kept for stage 2, a stated difference, to package 9; the columns of the two tables (TABLES) are reviewed before a
  data set leaves the machine (reviewers); the bound 1,024 A-scans / 4,096 export pixels stands; labels of scans
  with motion are 8b (the nominal scan has motion: until 8b the data set command leaves motion out of its scans).
[a passage on a matter that is no part of this work is left out]

## 16:43 UTC, 4 December: E27d closed
- **E27d (wf_c70a0728-f70, task wz3h2allm) RETURNED at about 16:38**: build and verify both back; saved
  octa/eval/draws/build_result_from_journal.json and verify_result_from_journal.json. Verdict 'the reading stands with
  limits': after 1, 5 and 20 labels null minus U is -0.0010 / -0.0016, +0.0005 / -0.0004, -0.0002 / +0.0002 (W 0.0032
  to 0.0051; floor 0.010): 'no difference that can be read'; resolves about 0.4 of a point; no-label difference
  +0.0041 (W_0 0.0034). Does NOT stand: 'washed out'; 'one draw of each set is enough'; 'the threshold explains it'
  (a sixth); 'nearer than two trainings of one draw' (like against like: no farther); 'start minus scratch the same
  for both' as a finding of its own. Seven faults (two B: wording for the owner; one kind of set). For E35: same
  seeds for all sets and more than one; scores at every threshold; like-against-like spread.
- FOR_THE_FINAL_COMPARISON.md: items 15, 16, 17 added at 16:43. Experiment log at 16:42 (rev 344): head .13388 hash
  d8c92fc5; E27d status .295764 hash 688d4787, result .296926 hash d1672eb7; H21 status .293874 hash 7893e3a1,
  evidence .294026 hash 65375a07. Task 53 completed.
- NEXT: the design of E35 (task 51) as a workflow: scout (the harness, the sets that exist, time per step of a
  larger network on this machine), two designs from different angles, a judge; then I decide and a build + check
  run follows. Requirements in FOR_THE_FINAL_COMPARISON items 10, 12, 13, 15, 16 and D22.
[a passage on a matter that is no part of this work is left out]
- 16:45: **PORT build:h1 RETURNED (about 16:44; wip/port-h1 at 4bbee45; places.py 1,717 lines, 91 tests; saved
  port_h1_result_from_journal.json in the scratchpad) and integrate:3 = THE CHECKPOINT IS RUNNING.** H1's points
  added to entry 12 of 9.0 (backup capillaries_spec_v3_before_entry12_h1_*.md). When the workflow returns (it stops
  after wave 3: only_waves, last_wave 3): read Q1 to Q6 in integrate:3's result, then (a) a picture of a field built
  by the package for the owner, (b) resume with the object of args/prepared_capillary-port_after_checkpoint.json,
  (c) refresh claude/octa-prototypes with the same screening, (d) the count on 22 judging eyes (D23 f).

## 17:03 UTC, 4 December: check-in of 17:02
- Machine at 17:02: load 3.7, 12 GB available, 9.4 GB disk free, kill count 3. One renice (pid 18080).
[a passage on a matter that is no part of this work is left out]
- Nothing new for the owner since 16:45 (E27d's result and the E35 design went in the message of 16:46). No picture.
- NEXT CHECK-IN ARMED FOR 17:31 UTC: [identifier left out].

## 17:35 UTC, 4 December: check-in of 17:31
- Machine at 17:31: load 1.0, 14 GB available, 9.3 GB disk free, kill count 3. No renice needed.
[a passage on a matter that is no part of this work is left out]
- **Instrument specification 10.2: 'Decided at 17:33 UTC, after the wave of packages 7b and 10 was integrated'**
  (backup instrument_spec_v3_before_decisions_1733.md): (1) a label reads what its picture shows at a displaced
  B-scan, slab bounds stay those of the A-scan's place; (2) the reach cuts larger steps of drawn scans, 'limited'
  counts A-scans; (3) a run that the chain would refuse is refused before run.json is written (public check in
  acquire; built by the fix stage); (4) frame of B-scan numbers for a left eye = the record's; (5) the columns of
  TABLES reviewed before a data set leaves the machine; the bound 1,024 / 4,096 stands; (6) until 8b every data set
  is without motion and blinks and says so; (7) events inside a B-scan stay left out.
- E35 scout's costs (one thread, shared machine): width 32 (4x, 471,617 parameters) pre-training 9.5 min, cells 75 /
  90 / 150 s; width 48 (9x, 1,059,937) pre-training 19.3 min, cells 143 / 172 / 287 s; width 80 (25x) 52.5 min and
  344 / 413 / 689 s. Loss falls for every size, nothing unstable in 300 steps. No saved network fits a larger size.
  Kreitner's set has no second draw (500 shipped pictures); random curves can be drawn again in minutes; a third
  draw of U takes about 30 minutes.
- Picture sent at 17:35: updates/instrument_motion_eye6001_1734.png (script updates/instrument_try/render_motion.py
  PREFIX PRESET OUT; eye 6001, angiovue_3mm: no motion, nominal, three times the nominal motion).
- NEXT CHECK-IN ARMED FOR 18:01 UTC: [identifier left out].

[a passage on a matter that is no part of this work is left out]

## 17:48 UTC, 4 December: THE PORT'S CHECKPOINT PASSED; the port resumed; three more runs launched
- **PORT: integrate:3 RETURNED 17:38, the checkpoint passes** (wip/capillary-port at d25b139; Q1 to Q6 on the three
  reference eyes, counted twice; the whole suite 2,322 passed in two runs; saved port_integrate3_result_from_journal.json
  in the scratchpad). **Entry 13 of 9.0** written 17:42 (backup capillaries_spec_v3_before_entry13_1742.md): the
  checkpoint; bed_present is NOT read by the pattern (fields reads bed_length alone; 1.1 amended again); the format
  stays version 1 and free to change until a command writes a network; for K (import sets without hemo; 164
  parameters pinned), for M (every test that makes a plan with the default of stems), for I (without_a_way; box
  order); left as built (network() does not validate; plexus.parameters and layers.parameters non-dict text).
- **PORT RESUMED 17:42: same run id wf_1c3bab99-32e, NEW TASK wey38jypv**, scriptPath
  octa/tools/wf/resume-capillary-port-after-checkpoint.js (capillary-port.js with the prepared args embedded as ARGS;
  the one line '}, args || {})' patched to '}, ARGS)' by hand because embed_args.py replaces only 'args.' reads; dry
  run through to 'checked'). Resume with that scriptPath and NO args. Waves 1a to 3 replayed from the journal (16
  results); build:k and build:m started 17:42, build:i queued; then integrate:4 (with my note on the solve's
  arterial roots), wave 5 (j), documents, two reviews, fix, check.
- Picture sent 17:44: updates/package_field_seed12_1743.png (script updates/draw_package_field.py SEED SIDE OUT with
  PYTHONPATH = wt/port_base/src: seed 12, 3 mm, 121,940 pieces; eye 7.1 s, field 7.7 s).
- Experiment log at 17:47 (rev 345): head .13388 hash f903107d; E29 status .192270 hash d8187ad3; new paragraph
  .355037 in E29's result cell (after .193376).
[a passage on a matter that is no part of this work is left out]
- **COUNT ON 22 JUDGING EYES LAUNCHED 17:48: wf_c2b86236-019, task wp69qyx5f** (script
  workflows/scripts/pattern-order-count-22-eyes-wf_c2b86236-019.js; args {scratch}; folder octa/round3/both/count22):
  count22:count (6 mm fields in states D, A, G with the second checker's cn_take.py as it is; about 48 builds, one
  at a time at nice 15) -> count22:recount (three eyes with code of its own). Returns {lost, counted, recount};
  then fix the sentence of D23 (f) in entry 11 and in the log's D23 row.
[a passage on a matter that is no part of this work is left out]

## 17:56 UTC, 4 December: E35's design judged, D24, the build launched
- **E35 design run wf_5ac16442-a43 (task wsumbiyed) RETURNED 17:52, lost []**; saved
  octa/eval/e35_design/results_from_journal.json. Judge: 'run the design I wrote' (octa/eval/e35_design/judge/design.md,
  499 lines; six-hour size). Network widths 32, 64, 128 (471,617 parameters) beside the small one; OCTA-500, five
  labels; U + null and random curves + a second draw (seed 20261204); pre-training seeds 0 and 1 for every set at
  both sizes (11 pre-trainings to make); two initialisations from scratch per draw; Q1 the gain at 0.002 on six
  draws (95 % interval over draws, floor 0.010); Q2 the kinds at 0.002 and 0.0003 on draws 0 to 2 (four differences
  across kinds against two inside); a gate first; 174 trainings, 321 planned of 360 minutes; clock 5.5 to 10 h.
- **D24 (mine, 17:55; log row .360898):** run now, six-hour size; four times with both questions; draws 3 to 5
  allowed; the judge's numbers stand; left out as the design says (Kreitner, the earlier set at the wider size, one
  and twenty labels, Giarratano, ROSE-1); nine times and twenty labels are a later experiment; no number quoted in a
  README. Log row E35 = .359212 (inserted after E34's row). FOR_THE_FINAL_COMPARISON item 18 added.
- **E35 BUILD LAUNCHED 17:55: wf_99f92ac9-c60, task wd60b7los** (script
  workflows/scripts/few-labels-larger-network-prepare-wf_99f92ac9-c60.js; args {scratch}; folder octa/eval/larger/
  with build/ and preflight/): larger:prepare (addendum, code, planted tests; no training on a real image) ->
  larger:preflight (independent; go / mends / no go) -> larger:launch (mends, the gate, the DETACHED queue; returns
  pid, log, a progress command, the resume command, the expected end). THE WORKFLOW ENDS WHEN THE QUEUE IS STARTED:
  I watch the queue at check-ins with the progress command; when it has ended, launch the second part (tables twice,
  answer, then an independent check as in few-labels-draws.js) as a new workflow.
[a passage on a matter that is no part of this work is left out]

## 18:02 UTC, 4 December: check-in of 18:01
[a passage on a matter that is no part of this work is left out]
- Machine at 18:01: load 3.7, 13 GB available, DISK 8.8 GB free (9.2 at 17:47: backup/r2 167 MB, count22 134 MB,
  port wave 4 work; port_h2_work is 1.2 GB), kill count 3. No renice needed.
- Journals at 18:01, no 'failed' row: port build:k, build:m; E34 build:8b; refresh:stage; count22:count;
  larger:prepare.
- NEXT CHECK-IN ARMED FOR 18:30 UTC: [identifier left out].

## 18:31 UTC, 4 December: check-in of 18:30
- Machine at 18:30: load 2.7, 14 GB available, DISK 8.65 GB free (above the 8.5 line; nothing deleted), kill count 3.
- Journals at 18:30, no 'failed' row: port build:k, build:m; E34 build:8b; refresh:stage (since 17:45); count22:
  count RETURNED 18:28 (51 builds, none failed; table octa/round3/both/count22/table.md, records.json), recount
  running; larger:prepare (since 17:55).
- **THE COUNT ON 22 EYES (unverified until the recount):** within 1.0 mm of the fovea the chosen order takes
  superficial bed in 5 of 22 eyes against G (6701 0.07 mm, 6702 0.24, 6925 0.13, 6930 0.54, 6933 0.06; nearest
  0.83 mm) and in 5 of 22 against D (6701 0.07, 6924 0.09, 6925 0.13, 6930 0.74, 6935 0.76; nearest 0.73 mm); 7 of
  22 by one or the other; never more than 1.1 % of the superficial bed within 1 mm. Within 1.5 mm: 18 and 19 of 22
  eyes, about 1 mm per eye. Totals per 6 mm field: 14.37 mm (5.19 to 21.46; 1.21 %) against G, 13.53 mm (8.13 to
  21.49; 1.15 %) against D. Left standing on no way under A: 0 in all 22 eyes. So of D23 (f): 'little' and 'none
  nearer than 0.7 mm' stand; 'rarely' and 'one eye of fourteen' do NOT (about one eye in four); the stage's own
  eyes 6701 and 6702 are among them. Fix entry 11 (f) and the log's D23 row when the recount is in.
- Experiment log at 18:31 (rev 350): row E34 brought up to date (status .240953 hash 31f2b48d; result .242141 hash
  3aaa2c3b).
- NEXT CHECK-IN ARMED FOR 18:59 UTC: [identifier left out].

## 18:37 UTC, 4 December: the count on 22 eyes is verified; D23 (f) amended
- **Count run wf_c2b86236-019 (task wp69qyx5f) RETURNED 18:36, lost []**; saved
  octa/round3/both/count22/results_from_journal.json. RECOUNT: 'the count stands' (three eyes 6930, 6934, 6935 with
  code of its own: all 24 numbers to the fourth decimal; the summary recomputed from records.json; 0 of 198 cells
  of the table differ). Its refinements: bounds rounded DOWN (nearest piece 0.8252 mm against G, 0.7291 against D:
  'none nearer than 0.8' and '0.7'); 5 of 22 by either comparison alone, 7 of 22 by one or the other, the SAME
  capillary missing against both in 2 of 22 eyes; in three of five eyes against G the delivered pattern lacks the
  part too; the count is one-sided (within 1 mm G lacks capillary of A in 4 of 22 eyes); lengths are along the
  vessel in 3-D (about a tenth shorter in the plane); shares are of bed 1 without the drawn vessels.
- **D23 (f) AMENDED 18:37** in entry 11 of 9.0 of capillaries_spec_v3.md (backup
  capillaries_spec_v3_before_D23f_count_1837.md): 'little, in about one eye in four or five', the numbers, 'rarely'
  withdrawn, nothing left standing in all 22 eyes. Log (rev 353): D23 row paragraph .339198 (find-and-replace of
  the sentence about the fovea) and one sentence added to item (3) of the head; head time 18:37.
- A find-and-replace op whose words are not in the doc denies the WHOLE call (find_none): quote the head as it
  reads now.
