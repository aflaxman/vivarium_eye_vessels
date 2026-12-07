async function __wf(args, agent, parallel, pipeline, phase, log, budget, workflow) {
const meta = {
  name: 'three-d-1-step-11-mend-in-a-copy',
  description: 'Experiment 3D-1: step 11 (seeds 3 and 4) mended in a copy of the harness so that an arm is trained at the steps of the row that called it; checked by someone who did not build it; digests for an amendment; the running harness is not touched',
  phases: [
    { title: 'Build', detail: 'the mend in a copy of the harness, with tests on made-up records' },
    { title: 'Check', detail: 'an independent reader: the diff, every combination of late arms and called rows, planted faults, the verdict' },
  ],
}

// args: { scratch, protocol_sha256, addendum_1_sha256, addendum_2_sha256, note }
const N = args.scratch
const E = N + '/three_d/exp1'
const P = E + '/protocol'
const H = E + '/harness'
const R = E + '/reading'
const OUT = E + '/followup/step11'

const COMMON = `THE PROJECT
A research software project simulates the blood vessels of the human retina and OCT angiography (OCTA) pictures of them, to make training data with exact labels. Its first experiment in three dimensions is called 3D-1: lumen and vessel kind for every voxel, stage S on simulated volumes. Its rule was fixed in writing before any training, in three texts that NOBODY CHANGES: the protocol, version 2 (${P}/protocol.md, SHA-256 ${args.protocol_sha256}), addendum 1 (${P}/addendum_1.md, SHA-256 ${args.addendum_1_sha256}) and addendum 2 (${P}/addendum_2.md, SHA-256 ${args.addendum_2_sha256}). Where they differ, the later text holds. The volume maker (${E}/volumes) and the training harness (${H}) were built, read by people who built neither, and gated. THE TRAINING QUEUE OF STAGE S IS RUNNING NOW, from ${H}, since 13:05 UTC on 5 December 2026, and will run for hours. NOTHING UNDER ${H} IS CHANGED, WRITTEN OR RUN BY ANYBODY IN THIS RUN: you read its code, and you work in a copy.

WHAT THIS RUN IS FOR: A MEND OF STEP 11, PREPARED IN A COPY (the coordinator's note: ${args.note}; read it first).
Step 11 of the protocol is the second try of a row of the reading: where a row is 'not decided' on three seeds with a large spread, seeds 3 and 4 of its arms are trained and scored, and the same tests are applied to the five d_i (protocol, section 5; addendum 1, A.15, point 3; addendum 2, section 4, point 4). It is a command of the queue, started by the coordinator after the queue has ended: run_queue.py --step-11 <rows>.
THE FAULT. As built (run_queue.steps_of_the_three_seeds; ${H}/DEPARTURES.md, point 66) a run of step 11 has 4,000 steps where its ARM was trained again because an arm of ANY of the arm's readings was not trained out, else 2,000. But a row is read at the steps that follow from ITS OWN arms (protocol 4.2; the queue's step 7b; the format of the reading, ${R}/records/FORMAT.md, 2.5 and 2.7): at 4,000 steps where one of the row's arms is 'not trained out' at 2,000 in trained_out.json, else at 2,000; and it has five seeds where every arm of the row has seeds 3 and 4 AT THE STEPS THE ROW IS READ AT. An arm that was trained again for one row keeps its runs of 2,000 steps, and every other row whose own arms were all trained out reads those. Example: H is 'not trained out', every other arm is trained out. R and H are trained again; S1 and S2 are read at 4,000 steps; S3, S4, S4-K and S5 at 2,000. S4 calls seeds 3 and 4. Step 11 as built trains R_s3_4000, R_s4_4000, N_s3 and N_s4; the row needs R_s3 and R_s4; it never has five seeds, and four trainings were for nothing.
THE MEND, exactly:
- Seeds 3 and 4 of an arm are trained and scored at the steps at which each row named on the command line is read: 4,000 where an arm of that row (places.READINGS) has 'not trained out' at 2,000 in trained_out.json, else 2,000. Where two named rows read the same arm at different steps, the arm gets its seeds 3 and 4 at both.
- Everything that follows a run of step 11 follows that run's own steps: the name of its folder (run_queue.run_dir), its thresholds, both scorers on the threshold fields, the scoring on the test eyes, the second scorer, the second freeze (scores_step_11.json, STEP_11_ENDED), what progress.py counts. What step 11 refuses stays (S2x; an arm that was cut; an arm whose seeds 1 and 2 were cut; before QUEUE_ENDED). Read how a second call of step 11 for further rows behaves today, and keep that behaviour; say in your result what it is.
- NOTHING ELSE CHANGES. Steps 1 to 10 of the queue are the code they were: what run_queue.py --list and --dry-run print without --step-11 is byte for byte what the harness as it stands prints, for every cut 0 to 6 and for every kind of trained_out.json (on made-up runs folders). The four scoring files rules.py, scores.py, scores_second.py and evaluate.py keep their SHA-256; so do train.py, nets.py and data.py. places.py and freeze.py change only if the mend cannot be made without, and then by the fewest lines; say why.
- ${H}/DEPARTURES.md is a list to which points are added: in the copy, point 66 is NOT rewritten; a new point at the end says what step 11 does now, why, and since when. README.md of the copy: where it describes step 11.
WHY IN A COPY: the queue is running from ${H}. The coordinator fixes the SHA-256 of the mended files in an amendment before any score of a test eye has been read by anybody, and puts them in the harness's place only if a row needs them, and only when no process of the harness runs.

CLOSED: not opened, not listed, by anybody in this run
- ${H}/runs and everything under it (the queue's records: scores are being written there), ${H}/cache, ${H}/cache_few, ${H}/runs_trial, ${H}/rules_trial.log, ${H}/kept_for_the_record, everything under ${N}/three_d/exp1_kept, ${E}/gate but for gate.json's key names where a function of the harness reads them (read the function, not the file), ${R}/a, ${R}/b, ${R}/compare, ${R}/records/answers.
- THE TEST EYES 6007 AND 6008 in any form. NOBODY runs evaluate.py, rules.py, train.py, freeze.py, print_scores.py, start_queue.sh or run_queue.py of ${H}, in any form. In your COPY you run run_queue.py only with --list or --dry-run and only on MADE-UP runs folders (the environment variable EXP3D_RUNS names the runs folder, EXP3D_CACHE the cache: read places.py; ${H}/made_up.py and the harness's own tests show how made-up records are written). Nothing is trained and nothing is scored in this run: step 11's trainings and scorings are the functions that steps 2 to 10 use, called with other steps, and that is shown by the plan and by reading, not by running them.
- No score of any method on any eye is made, printed or read.
- Every real picture, array or label of any data set; ${N}/octa/data; ${N}/octa/eval; everything under ${N}/octa/round3.

PLACES AND MACHINE
- Your work goes under ${OUT} and nowhere else. Nothing goes into the repository /home/user/vivarium_eye_vessels and no git command changes anything.
- The copy: places.py finds the experiment's folder as the parent of the folder it lies in. So make a tree ${OUT}/tree whose folder harness holds the copy of the harness's code and text (the regular files at the top of ${H} that end in .py, .md, .sh or .json; NOT its folders and NOT its logs), and whose other entries the code needs to run its tests are symbolic links to the experiment's own (protocol, volumes, truth, src_octa: read places.py and the tests for what they open). No link to ${H}/runs, to a cache, to torch_processes.log or to anything closed. Find out from the tests themselves what they need; a test that would need a closed place is not run, and you say which.
- How the harness is run (from the copy's folder): the instrument's Python is PYTHONPATH=../src_octa/src /opt/vev/bin/python -B; the Python with PyTorch is ../../../octa/eval/venv/bin/python -B relative to ${H} (use its absolute path ${N}/octa/eval/venv/bin/python from the copy). pytest with -p no:cacheprovider and --basetemp under ${OUT}/tmp.
- Four processors shared with the training queue, which has priority, and with other runs: everything at nice -n 15, at most two threads, one process at a time, a run of new code under ( ulimit -v 6000000; timeout 600 ... ). Disk: look with df -m ${N} before writing more than 20 MB and stop below 8,300 MB free; ${OUT} stays under 30 MB (remove your pytest folders at the end).
- Read the clock (date -u) in the same step as any time you write. Foreground sleep is blocked. If a tool or a safeguard refuses something, do not work around it; say what was refused, in your result.
- No word about how the work was organised goes into a file that is meant to last (code, README, DEPARTURES): no 'agent', no 'workflow', no name of an AI product. Code: Python with type hints, black style at 94 columns (/opt/vev/bin/black -l 94), sparse comments. Plain words, short sentences.
- Every stage writes its result IN FULL as JSON to the file its task names before it returns.`

const BUILD = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    built: { type: 'string', enum: ['built as the note asks', 'built with the departures I list', 'not built'] },
    in_three_sentences: { type: 'string' },
    tree: { type: 'string' },
    files_changed: { type: 'array', items: { type: 'string' }, description: 'every file of the copy that differs from the harness, with the SHA-256 of both' },
    files_unchanged_sha256: { type: 'string', description: 'that the four scoring files, train.py, nets.py and data.py have the SHA-256 they have in the harness' },
    what_a_second_call_does: { type: 'string' },
    tests_run: { type: 'string' },
    plan_of_steps_1_to_10: { type: 'string', description: 'how it was shown that --list and --dry-run without --step-11 print the same bytes as the harness as it stands' },
    departures: { type: 'array', items: { type: 'string' } },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'built', 'in_three_sentences', 'tree', 'files_changed', 'files_unchanged_sha256', 'what_a_second_call_does', 'tests_run', 'plan_of_steps_1_to_10', 'departures', 'for_the_coordinator', 'not_checked', 'refused_by_a_safeguard'],
}

const CHECK = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    verdict: { type: 'string', enum: ["the mended files may be put in the harness's place when a row needs them", 'the same, once the small things I list are mended', 'not yet'] },
    in_three_sentences: { type: 'string' },
    digest_file: { type: 'string', description: 'path of a file in the form of sha256sum that names every mended file with its SHA-256, and every file that must be unchanged' },
    digests: { type: 'array', items: { type: 'string' } },
    the_diff: { type: 'string', description: 'which functions of which files differ, and that nothing else does' },
    every_combination: { type: 'string', description: 'how many combinations of late arms, cuts and called rows were held, and what was found' },
    planted_faults: { type: 'string' },
    findings: { type: 'array', items: { type: 'string' } },
    small_things: { type: 'array', items: { type: 'string' } },
    how_to_put_it_in_place: { type: 'array', items: { type: 'string' }, description: 'the exact commands for the coordinator, in order, with what to check after each' },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'verdict', 'in_three_sentences', 'digest_file', 'digests', 'the_diff', 'every_combination', 'planted_faults', 'findings', 'small_things', 'how_to_put_it_in_place', 'for_the_coordinator', 'not_checked', 'refused_by_a_safeguard'],
}

phase('Build')

const built = await agent(`${COMMON}

YOUR TASK: BUILD THE MEND IN A COPY. Read first: the coordinator's note; the protocol's 4.2 and sections 5 and 6 (step 7b, step 11); addendum 1, A.15, point 3; addendum 2, section 4, point 4, and in its section 9 the row 'step 11'; ${H}/README.md and ${H}/DEPARTURES.md (points 56 to 79, point 66 above all); ${H}/run_queue.py whole (steps_of_the_three_seeds, trained_again, arms_of_step_11, plan_step_11, write_step_11, step_9_refusal, scorers_on_the_threshold_fields, run_dir, the main function), ${H}/freeze.py (runs_of_step_11, freeze_step_11 and whatever names the runs of step 11), ${H}/progress.py, ${H}/places.py, ${H}/made_up.py, the tests that hold step 11 today (search the tests for step_11); ${R}/records/FORMAT.md, 1.6, 2.5 and 2.7 (what the reading asks of the runs of step 11).
1. Make the tree and the copy as said above. Write down the SHA-256 of every file of the harness that you copied, before you change anything (${OUT}/digests_before.txt, in the form of sha256sum).
2. Make the mend in the copy, by the fewest lines that do it. The function that says with which steps a run of step 11 is made takes the row into account; the plan of step 11 lists, for every named row and every arm of it that may get seeds, the runs of seeds 3 and 4 at the row's steps, each once.
3. Tests in the copy (a file of its own, test_step_11_at_the_steps_of_the_row.py, on made-up runs folders): the example above (H late: S4 gets R_s3, R_s4, N_s3, N_s4 at 2,000 steps and S1 gets R and H at 4,000); a row at 4,000 steps; two named rows that read R at different steps (R gets both, each once); every arm late; no arm late (the plan of step 11 is what it was); a cut arm; seeds 1 and 2 cut; S2x refused; before QUEUE_ENDED refused; the names that the second freeze gathers are those that FORMAT.md 1.6 and 2.7 read (a row has five seeds at the steps it is read at). And one test that the plan of steps 1 to 10 is unchanged: --list and --dry-run without --step-11 print the same bytes from the copy as from a second, untouched copy of the harness's files (make that second copy in ${OUT}/tree_as_it_stands the same way; never run ${H} itself), for every cut 0 to 6 and at least six made-up trained_out.json files.
4. Run the tests of the copy that can run without a closed place (the harness has 146 tests under pytest and 15 with PyTorch; say how many you ran and which you left out and why), and black.
5. DEPARTURES.md and README.md of the copy as said above.
6. ${OUT}/the_mend.diff: the unified diff of the copy against the files as they stand, and ${OUT}/digests_after.txt.
Write your result in full to ${OUT}/build.json and return the summary asked for. About seventy-five minutes.`, { label: 'step11:build', phase: 'Build', schema: BUILD })
if (!built) return { lost: 'step11:build' }
if (built.built === 'not built') return { built, verdict: 'not built' }

phase('Check')

const checked = await agent(`${COMMON}

YOUR TASK: CHECK THE MEND AS SOMEONE WHO DID NOT BUILD IT, AND GIVE THE VERDICT. The builder's account: ${OUT}/build.json; the tree with the copy: ${OUT}/tree/harness; the untouched copy: ${OUT}/tree_as_it_stands/harness; the diff: ${OUT}/the_mend.diff. You change nothing in the builder's tree: what you try, you try in a copy of your own under ${OUT}/check (make it), and what has to change goes into your list.
1. THE DIFF. Make it again yourself between the mended copy and the harness's files as they stand NOW (read ${H}'s files to compare; do not run them): which functions of which files differ? Does anything differ that the mend does not need? Do the four scoring files, train.py, nets.py and data.py have the SHA-256 that they have in ${H}? Is the untouched copy byte for byte ${H}'s files?
2. EVERY COMBINATION. Write a check of your own (${OUT}/check/every_combination.py) that does not use the builder's new function to say what is right: for every set of arms that is 'not trained out' at 2,000 steps (all 256 sets of the eight arms, or say why fewer), every cut 0 to 6, and every set of rows named for step 11 (the rows of places.READINGS; at least every single row and every pair, and all of them together): the runs that the texts ask (for each named row that may call: each arm of the row that may get seeds, seeds 3 and 4, at 4,000 steps where an arm of THAT row is late, else 2,000), worked out from places.READINGS and the cut rules alone, against the training jobs that the mended plan lists on a made-up runs folder. They must be the same sets, each run once, and every later job of step 11 (thresholds, the two scorers, the test scoring, the freeze) must name the same runs. Say how many combinations you held and every one that differs.
3. STEPS 1 TO 10 ARE WHAT THEY WERE: --list and --dry-run without --step-11 from the mended copy and from the untouched copy, on made-up runs folders, for every cut and at least ten kinds of trained_out.json (none late, each arm late alone, several late, no file yet): the same bytes.
4. PLANT AT LEAST TEN FAULTS in your own copy of the mend, one at a time (the row's steps taken from the arm again; 'any arm late' for 'an arm of the row late'; one of two rows' steps dropped; a run listed twice; seed 3 without seed 4; the freeze gathering the wrong name; a cut arm given seeds; S2x let through; the 2D arm forgotten; the threshold job with the wrong steps): does a test of the builder notice each? One that no test notices: say which test has to hold what.
5. THE TESTS of the mended copy, run by you (which ran, which could not run without a closed place), and black --check.
6. THE READING: does a row of ${R}/records/FORMAT.md 2.7 ('every arm of the row has the runs of seeds 3 and 4 at read_at_steps in scores_step_11.json') now find its runs in every combination of point 2? Is FORMAT.md 1.6's sentence on the names of the runs of step 11 still true to the letter with the mend, and if not, what must it say?
7. THE DIGEST FILE for the coordinator's amendment: ${OUT}/digests_of_the_mend.txt in the form of sha256sum (run in ${OUT}/tree/harness): every file that the mend changes or adds, then, after a comment line, every file that must be unchanged with the SHA-256 that it has in ${H}.
8. HOW TO PUT IT IN PLACE, for the coordinator, as exact commands in order: what to check first (no process of the harness runs; the files of ${H} still have the SHA-256 of digests_before.txt), the copies of the files as they stand (into ${OUT}/harness_before_the_mend), the copying in, the digests after, the tests to run then and what they must print, and how to go back.
The verdict is 'not yet' if a combination of point 2 differs, if steps 1 to 10 differ in a byte, if a scoring file differs, or if a planted fault that changes which runs are made goes unnoticed.
Write your result in full to ${OUT}/check.json and return the summary asked for. About sixty minutes.`, { label: 'step11:check', phase: 'Check', schema: CHECK })
if (!checked) return { lost: 'step11:check', built }

return { built, checked, verdict: checked.verdict }
}
