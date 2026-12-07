async function __wf(args, agent, parallel, pipeline, phase, log, budget, workflow) {
const meta = {
  name: 'three-d-1-step-11-one-test-more',
  description: 'Experiment 3D-1: the one test that the check of the step-11 mend asked for is added to the copy, the digests are taken again, and someone who added nothing plants the fault again and gives the verdict',
  phases: [
    { title: 'Add', detail: 'one test in the new test file of the copy; the digest files taken again' },
    { title: 'Check', detail: 'the diff is one test; the planted faults again; the verdict' },
  ],
}

// args: { scratch, protocol_sha256, addendum_1_sha256, addendum_2_sha256, note }
// The arguments of the launch of 15:18 UTC, 5 December 2026, written in so that nothing is typed again:
// a run resumed with this file takes NO args.
const RESUME = {"scratch": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad", "protocol_sha256": "6350e1276309ecc5f6e6af3c09d350fd52dddf910607eca6fa13faa300df6ba4", "addendum_1_sha256": "be3203b755e4ecc4ba641551928ba8ef0b916cd0947114415d1069a1d71b578e", "addendum_2_sha256": "afba01c66815823c2ad83b110c808fabd3af0ae383c7bc6da8fe045ff21c2007", "note": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1/followup/step11/NOTE_FROM_THE_COORDINATOR_1342.md"}
const ARGS = Object.assign({}, RESUME, (typeof args === 'object' && args) || {})
const N = ARGS.scratch
const E = N + '/three_d/exp1'
const P = E + '/protocol'
const H = E + '/harness'
const R = E + '/reading'
const OUT = E + '/followup/step11'

const COMMON = `THE PROJECT
A research software project simulates the blood vessels of the human retina and OCT angiography (OCTA) pictures of them, to make training data with exact labels. Its first experiment in three dimensions is called 3D-1: lumen and vessel kind for every voxel, stage S on simulated volumes. Its rule was fixed in writing before any training, in three texts that NOBODY CHANGES: the protocol, version 2 (${P}/protocol.md, SHA-256 ${ARGS.protocol_sha256}), addendum 1 (${P}/addendum_1.md, SHA-256 ${ARGS.addendum_1_sha256}) and addendum 2 (${P}/addendum_2.md, SHA-256 ${ARGS.addendum_2_sha256}). Where they differ, the later text holds. The volume maker (${E}/volumes) and the training harness (${H}) were built, read by people who built neither, and gated. THE TRAINING QUEUE OF STAGE S IS RUNNING NOW, from ${H}, since 13:05 UTC on 5 December 2026, and will run for hours. NOTHING UNDER ${H} IS CHANGED, WRITTEN OR RUN BY ANYBODY IN THIS RUN: you read its code, and you work in a copy.

WHAT THIS RUN IS FOR: A MEND OF STEP 11, PREPARED IN A COPY (the coordinator's note: ${ARGS.note}; read it first).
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


const ADD = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    in_three_sentences: { type: 'string' },
    the_test: { type: 'string', description: 'its name, what it holds, and that it fails on the planted fault and passes without it' },
    files_changed: { type: 'array', items: { type: 'string' }, description: 'each with its SHA-256 before and after' },
    tests_run: { type: 'string' },
    digest_file_sha256: { type: 'string' },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'in_three_sentences', 'the_test', 'files_changed', 'tests_run', 'digest_file_sha256', 'for_the_coordinator', 'not_checked', 'refused_by_a_safeguard'],
}

const VERDICT = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    verdict: { type: 'string', enum: ["the mended files may be put in the harness's place when a row needs them", 'not yet'] },
    in_three_sentences: { type: 'string' },
    the_diff_since_the_first_check: { type: 'string' },
    planted_faults: { type: 'string' },
    digest_file: { type: 'string' },
    digest_file_sha256: { type: 'string' },
    first_four_lines: { type: 'array', items: { type: 'string' } },
    harness_unchanged: { type: 'string' },
    how_to_put_it_in_place_changes: { type: 'array', items: { type: 'string' }, description: 'what of the nine steps of the first check has to read otherwise now (a count of tests, a digest), each with its new words; empty if nothing' },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'verdict', 'in_three_sentences', 'the_diff_since_the_first_check', 'planted_faults', 'digest_file', 'digest_file_sha256', 'first_four_lines', 'harness_unchanged', 'how_to_put_it_in_place_changes', 'for_the_coordinator', 'not_checked', 'refused_by_a_safeguard'],
}

const WHERE = `WHERE THINGS STAND. The mend was built in the copy ${OUT}/tree/harness (the builder's account: ${OUT}/build.json; the diff against the harness as it stands: ${OUT}/the_mend.diff) and checked by someone who did not build it (${OUT}/check.json, the folder ${OUT}/check with its scripts every_combination.py and plant_faults.py and their results). The check held 227,584 combinations and found the plan right in all of them, steps 1 to 10 the same bytes, and 22 of 23 planted faults noticed by a test. Its verdict is 'not yet' for ONE reason (its findings, point 5; its small things, point 1): no test of ${OUT}/tree/harness/test_step_11_at_the_steps_of_the_row.py holds what step 11 does with an arm whose word in trained_out.json is 'not checked', or that has no entry: a planted fault that reads such an arm as 'not trained out' (and so plans 4,000 steps for its row) passes every test. The check says that run_queue.py needs no change. The digest file for the coordinator's amendment is ${OUT}/digests_of_the_mend.txt (four lines for the files that the mend changes or adds, a comment line, 46 lines for the files that must be unchanged).`

phase('Add')

const added = await agent(`${COMMON}

${WHERE}

YOUR TASK: ADD THE ONE TEST, AND TAKE THE DIGESTS AGAIN. You change ONE file of the copy, test_step_11_at_the_steps_of_the_row.py, by adding to it, and no line of run_queue.py or of any other code. Keep the file as it stands first: cp -p it to ${OUT}/before_one_test_more/ (make the folder) with digests_of_the_mend.txt, digests_after.txt and DEPARTURES.md of the copy.
1. THE TEST (one test function, or one with a few made-up trained_out.json files; in the style of the file): an arm of a row whose word at 2,000 steps is 'not checked', and an arm that has no entry in at_2000, leave the row at 2,000 steps (steps_of_the_row and the trainings that plan_step_11 lists), unless another arm of the same row has 'not trained out', which makes it 4,000. Use rows and arms for which step 11 does not refuse the call, and say in a comment of one line where the three words come from (run_queue.trained_out_words).
2. SHOW THAT IT HOLDS WHAT WAS MISSING: in a copy of your own under ${OUT}/one_test_more (not in the builder's tree) plant the fault of the check (read ${OUT}/check/plant_faults.py for its fault 21 and plant it the same way): the new test fails there, and passes on the mend as it stands.
3. Run the whole new test file in the copy (as the builder ran it: its account has the command; now one test more must pass) and black -l 94 --check.
4. DEPARTURES.md of the copy names the tests that were run in the copy and their counts (the text after point 80). If a count there is no longer true with one test more, change that number and nothing else, and say so. README.md is not changed unless it names the count.
5. THE DIGESTS AGAIN: ${OUT}/digests_after.txt (all files of the copy) and the first four lines of ${OUT}/digests_of_the_mend.txt (the files that the mend changes or adds: only the lines of the files you changed get a new SHA-256); the 46 lines below the comment are not touched. Then, run in ${OUT}/tree/harness: sha256sum -c --strict ${OUT}/digests_of_the_mend.txt prints 50 lines ': OK'. Give the SHA-256 of digests_of_the_mend.txt itself.
6. The harness itself: its files still have the SHA-256 of ${OUT}/digests_before.txt (run sha256sum -c in ${H}; that reads the files and runs nothing).
Write your result in full to ${OUT}/one_test_more.json and return the summary asked for. About thirty minutes.`, { label: 'step11:one-test-more', phase: 'Add', schema: ADD })
if (!added) return { lost: 'step11:one-test-more' }

phase('Check')

const verdict = await agent(`${COMMON}

${WHERE}

SINCE THEN one test was added to the new test file of the copy and the digests were taken again (the account: ${OUT}/one_test_more.json; the files as they stood before: ${OUT}/before_one_test_more).

YOUR TASK: CHECK THAT, AND GIVE THE VERDICT. You built nothing, added nothing and made none of the earlier checks. You change nothing in ${OUT}/tree; what you try, you try in a copy of your own under ${OUT}/check_again (make it).
1. THE DIFF SINCE THE FIRST CHECK: between ${OUT}/before_one_test_more and the copy as it stands: the test file gained one test (or one test and what it needs) and lost or changed no other line; DEPARTURES.md changed in a count of tests or not at all; run_queue.py, README.md and every other file of the copy have the SHA-256 that the first check's digest file had for them.
2. THE NEW TEST: read it against the mend's steps_of_the_row and runs_at_the_steps_of_the_rows and against run_queue.trained_out_words (which words can stand in trained_out.json). Does it hold all three words and a missing entry, alone and beside a late arm of the same row?
3. THE PLANTED FAULTS AGAIN: run the first check's ${OUT}/check/plant_faults.py as it is meant to be run (read it first; run it from a copy in your folder if it writes beside itself) on the copy as it stands: all 23 faults, and the one that was not noticed (an arm that is 'not checked' read as not trained out) above all. Then plant three of your own making around the same place (an arm without an entry read as late; 'not checked' at 2,000 read from at_4000; the word compared without its exact spelling) and say which test notices each.
4. THE TESTS of the copy: the new file whole, and black --check.
5. THE DIGEST FILE: run in ${OUT}/tree/harness, sha256sum -c --strict ${OUT}/digests_of_the_mend.txt prints 50 lines ': OK'; give its first four lines and its own SHA-256. The harness's own files still have the SHA-256 of ${OUT}/digests_before.txt (sha256sum -c in ${H}: it reads and runs nothing).
6. THE NINE STEPS 'how to put it in place' of the first check (${OUT}/check.json): which of them has to read otherwise now (the count of tests that pass in the harness's place; a digest)? Give the new words for each such step.
The verdict is the positive one only if the fault that was not noticed is noticed now, nothing but the test (and a count in DEPARTURES.md) changed, and the digest file verifies.
Write your result in full to ${OUT}/check_again.json and return the summary asked for. About forty minutes.`, { label: 'step11:check-again', phase: 'Check', schema: VERDICT })
if (!verdict) return { lost: 'step11:check-again', added }

return { added, verdict: verdict.verdict, checked: verdict }
}
