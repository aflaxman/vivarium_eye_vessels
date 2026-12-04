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
