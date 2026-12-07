async function __wf(args, agent, parallel, pipeline, phase, log, budget, workflow) {
const meta = {
  name: 'three-d-1-step-11-test-at-4000',
  description: 'Experiment 3D-1: the test that the second check of the step-11 mend had ready (a record with runs of 4,000 steps) is put into the copy, the digests are taken again, and someone who added nothing checks it',
  phases: [
    { title: 'Add', detail: 'the test with an at_4000 part in the test file of the copy; a paragraph in DEPARTURES.md; the digest files taken again' },
    { title: 'Check', detail: 'the diff is one test and one paragraph; the planted faults again; the verdict' },
  ],
}

// args: { scratch, protocol_sha256, addendum_1_sha256, addendum_2_sha256, note }
// The arguments of the two runs before this one (the mend in a copy, the one test more), written in so that
// nothing is typed again: this file takes NO args.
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

const WHERE = `WHERE THINGS STAND. The mend was built in the copy ${OUT}/tree/harness (the builder's account: ${OUT}/build.json; the diff against the harness as it stands: ${OUT}/the_mend.diff) and checked by someone who did not build it (${OUT}/check.json; the folder ${OUT}/check with every_combination.py and plant_faults.py): 227,584 combinations, the plan right in all of them, steps 1 to 10 the same bytes, 22 of 23 planted faults noticed; 'not yet' for one fault that no test noticed (an arm that is 'not checked' read as not trained out). One test was then added to the copy's new test file at 15:26 UTC (${OUT}/one_test_more.json; the files of before: ${OUT}/before_one_test_more) and a second check, by someone who added nothing, gave the positive verdict at 16:13 UTC (${OUT}/check_again.json; its folder ${OUT}/check_again/second): fault 21 is noticed now, all 23 are, the digest file ${OUT}/digests_of_the_mend.txt verifies (its SHA-256 then: dab947152a1af74ded7bbf6ba46ba4a59d4207a2f9463d3d0a9af28fc4dd2ecd).
THE SECOND CHECK FOUND ONE THING MORE (check_again.json: for_the_coordinator, point 1; in_three_sentences): no made-up trained_out.json of the test file has an at_4000 part. The real file has one as soon as an arm was trained again, and that is the only case in which the mend changes a run. Two faults of the second check's own making that read at_4000 pass every test: m2 (the word of an arm that is 'not checked' at 2,000 steps read from at_4000; ${OUT}/check_again/second/my_fault_m2_not_checked_read_from_at_4000.diff) and m2x (an arm with an entry under at_4000, that is an arm that was trained again, counted as late: with H late it reads S4 at 4,000 steps and plans R_s3_4000 and N_s3_4000 for it, the mistake that the mend is for, made in another place; ${OUT}/check_again/second/my_fault_m2x_an_entry_at_4000_read_as_late.diff). The mend as it stands has neither fault (read; and held on 1,410 made-up files, 14,100 plans, none differs: ${OUT}/check_again/second/with_a_word_at_4000.py and .json). The second check wrote and tried a test that notices both: ${OUT}/check_again/second/candidate/test_the_words_at_4000_steps.py (the_candidate.json and try_the_candidate.py beside the folder).
THE COORDINATOR HAS DECIDED: that test goes into the test file of the copy before the digests are fixed in an amendment, and it is the LAST test added to the copy. DEPARTURES.md of the copy says 'the_mend.diff is the whole change', which is no longer true of the test file: it gets a dated paragraph after the text of point 80 that names the two tests added since. No line of run_queue.py or of any other code changes.`

phase('Add')

const added = await agent(`${COMMON}

${WHERE}

YOUR TASK: PUT THE TEST WITH AN at_4000 PART INTO THE TEST FILE, ADD THE PARAGRAPH TO DEPARTURES.md, AND TAKE THE DIGESTS AGAIN. You change TWO files of the copy, both by ADDING lines and by nothing else: test_step_11_at_the_steps_of_the_row.py and DEPARTURES.md. No line of run_queue.py or of any other code. Keep first, with cp -p, in ${OUT}/before_test_at_4000/ (make the folder): the test file, DEPARTURES.md, digests_of_the_mend.txt and digests_after.txt as they stand. Your own work folder: ${OUT}/test_at_4000 (make it). The folders ${OUT}/check, ${OUT}/check_again, ${OUT}/one_test_more and ${OUT}/before_one_test_more are other people's: read them, change nothing in them.
1. THE TEST. Read the candidate (${OUT}/check_again/second/candidate/test_the_words_at_4000_steps.py) against the mend's steps_of_the_row and runs_at_the_steps_of_the_rows and against what the queue writes into trained_out.json when an arm was trained again (run_queue.trained_out_words, trained_again, and the function that writes the at_4000 part). Put it into the test file after the test that was added at 15:26 UTC (the last test of the part 'the plan of step 11'), in the style of the file and with its helpers. You may change its words where the file's style asks, not what it holds: made-up trained_out.json files that HAVE an at_4000 part; the row of an arm that was trained again for ANOTHER row is still read at 2,000 steps and gets its seeds 3 and 4 at 2,000 steps; a word under at_4000 never changes the steps of a row; the row whose own arm is 'not trained out' at 2,000 is at 4,000 whatever at_4000 says. If you find that the candidate holds something that the texts do not ask, or misses one of these, say so and write the test as the texts ask.
2. SHOW THAT IT HOLDS WHAT WAS MISSING: in a copy of your own under ${OUT}/test_at_4000 (not in the builder's tree) plant m2 and m2x, each alone, as the second check planted them (its diffs; ${OUT}/check_again/second/my_faults.py shows how). The new test fails on each and passes on the mend as it stands; the other tests that start no process pass on each, as they did for the second check (say if one does not).
3. Run the whole new test file in the copy (the builder's account has the command; one test more must pass now) and /opt/vev/bin/black -l 94 --check on it.
4. DEPARTURES.md OF THE COPY: point 80 and the text after it are not rewritten. Add after them one dated paragraph (read the clock) that says, in the plain words of the file: two tests were added to test_step_11_at_the_steps_of_the_row.py after the_mend.diff was taken; the name of each, when it was added (15:26 UTC and now) and in one sentence what it holds; where the two changes lie (../followup/step11/one_test_more/the_one_test_more.diff and the diff of your change, which you write to ${OUT}/test_at_4000/the_test_at_4000.diff); the counts of the dated runs of the whole file since (23 passed at 15:31 UTC and at 16:10 UTC; your own run). So that 'the_mend.diff is the whole change' is true again with these two diffs beside it. (${OUT}/one_test_more.json has a line that its writer drafted for this: a_line_for_departures_md_if_the_coordinator_wants_one.) No word about how the work was organised.
5. THE DIGESTS AGAIN: ${OUT}/digests_after.txt (all files of the copy), and in ${OUT}/digests_of_the_mend.txt line 1 (DEPARTURES.md) and line 4 (the test file) get their new SHA-256; lines 2 and 3, the comment line and the 46 lines below it are not touched. Then, run in ${OUT}/tree/harness: sha256sum -c --strict ${OUT}/digests_of_the_mend.txt prints 50 lines ': OK'. Give the SHA-256 of digests_of_the_mend.txt itself, and its first four lines.
6. The harness itself: its files still have the SHA-256 of ${OUT}/digests_before.txt (run sha256sum -c in ${H}; that reads the files and runs nothing).
Write your result in full to ${OUT}/test_at_4000.json and return the summary asked for (under 'the_test': its name, what it holds, and that it fails on m2 and on m2x and passes without them). About thirty minutes.`, { label: 'step11:test-at-4000', phase: 'Add', schema: ADD })
if (!added) return { lost: 'step11:test-at-4000' }

phase('Check')

const verdict = await agent(`${COMMON}

${WHERE}

SINCE THEN that test was put into the test file of the copy, a paragraph was added to DEPARTURES.md of the copy and the digests were taken again (the account: ${OUT}/test_at_4000.json; the files as they stood before: ${OUT}/before_test_at_4000; the work folder: ${OUT}/test_at_4000).

YOUR TASK: CHECK THAT, AND GIVE THE VERDICT. You built nothing, added nothing and made none of the earlier checks. You change nothing in ${OUT}/tree; what you try, you try in a copy of your own under ${OUT}/check_third (make it). The folders of the earlier stages are other people's: read them, change nothing in them.
1. THE DIFF SINCE THE SECOND CHECK: between ${OUT}/before_test_at_4000 and the copy as it stands: the test file gained one test (or one test and what it needs) and lost or changed no other line; DEPARTURES.md gained lines after the text of point 80 and lost or changed none; run_queue.py, README.md and every other file of the copy have the SHA-256 that the digest file of the second check had for them (${OUT}/before_test_at_4000/digests_of_the_mend.txt).
2. THE NEW TEST: read it against the mend's steps_of_the_row and runs_at_the_steps_of_the_rows and against what the queue writes into trained_out.json when an arm was trained again. Does it hold a file with an at_4000 part, the row of an arm that was trained again for another row (2,000 steps), every word that can stand under at_4000, and the row whose own arm is late (4,000 steps)?
3. THE PLANTED FAULTS AGAIN, on the copy as it stands: the first check's 23 (${OUT}/check/plant_faults.py, as it is meant to be run; from a copy in your folder if it writes beside itself); the five of the one test more (${OUT}/one_test_more: fault 21 and 21a to 21d); the second check's own (${OUT}/check_again/second/my_fault_*.diff: m1, m1x, m2, m2x, m3, m3x; my_faults.py shows how they were planted). Say for each which test notices it; m2 and m2x above all. Then plant two of your own making around the words at 4,000 steps and say which test notices each.
4. THE TESTS of the copy: the new file whole, and black --check.
5. THE DIGEST FILE: run in ${OUT}/tree/harness, sha256sum -c --strict ${OUT}/digests_of_the_mend.txt prints 50 lines ': OK'; give its first four lines and its own SHA-256. The harness's own files still have the SHA-256 of ${OUT}/digests_before.txt (sha256sum -c in ${H}: it reads and runs nothing).
6. THE NEW PARAGRAPH OF DEPARTURES.md: is every sentence of it true (the names of the two tests, when each was added, what each holds, where the two diffs lie and that they are the whole change to the test file since the_mend.diff, the counts of the dated runs)? Nothing in it about how the work was organised.
7. THE NINE STEPS 'how to put it in place' of the first check (${OUT}/check.json), with the changes that the second check gave (${OUT}/check_again.json: how_to_put_it_in_place_changes): which of them has to read otherwise now (the four lines and the SHA-256 of the digest file; the count of tests that pass in the harness's place)? Give the new words for each such step, whole.
THE RULE OF THE VERDICT. The coordinator has decided that this is the last test added to the copy. The verdict is the positive one if m2 and m2x are noticed now, nothing changed since the second check but the test file (by added lines) and DEPARTURES.md (by added lines), and the digest file verifies. A further fault of your own that no test notices does NOT make the verdict 'not yet', unless it shows that the MEND ITSELF (run_queue.py of the copy) does something that the texts do not ask on a record that the queue can write: list every such fault under for_the_coordinator, with whether the queue can write the state, so that the amendment can accept it in writing. In your result 'the_diff_since_the_first_check' holds the diff since the SECOND check.
Write your result in full to ${OUT}/check_third.json and return the summary asked for. About forty minutes.`, { label: 'step11:check-third', phase: 'Check', schema: VERDICT })
if (!verdict) return { lost: 'step11:check-third', added }

return { added, verdict: verdict.verdict, checked: verdict }
}
