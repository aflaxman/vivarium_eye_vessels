async function __wf(agent, parallel, pipeline, phase, log, budget, workflow) {
const meta = {
  name: 'three-d-2-options',
  description: 'After experiment 3D-1 ended undecided: four readers establish what is known, three designers propose a second 3D experiment from different angles, two reviewers attack the designs, a judge writes the options for the owner and a checker traces its numbers',
  phases: [
    { title: 'Understand', detail: 'what the fixed texts say follows; how the trainings ran; the scores as a pilot; what the package can supply' },
    { title: 'Design', detail: 'three designs apart: the smallest change, on the package\'s own eyes, question first' },
    { title: 'Judge', detail: 'two reviewers attack all designs; a judge writes the options; a checker traces the numbers' },
  ],
}

// No args: every constant stands here, so that a resume needs none.
const N = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad'
const E = N + '/three_d/exp1'
const P = E + '/protocol'
const H = E + '/harness'
const RUNS = H + '/runs'
const O = N + '/three_d/exp2_options'

const lost = (stage, so_far) => ({ lost: stage, ...so_far })

const COMMON = `THE PROJECT
A research software project simulates the blood vessels of the human retina and OCT angiography (OCTA) pictures of them, to make training data with exact labels. Its owner expects simulated data to matter most for tasks in three dimensions, where people can hardly draw the truth. The first experiment in three dimensions, 3D-1, has ended. It asked seven questions (rows S1, S2, S2x, S3, S4, S4-K, S5) of small networks trained on simulated OCTA volumes: lumen and vessel kind for every voxel, with depth physics that are ASSUMED (nobody has measured these forms on a clinical device). Its rule was fixed in writing before any training: the protocol, version 2 (${P}/protocol.md), addendum 1 (${P}/addendum_1.md) and addendum 2 (${P}/addendum_2.md); where they differ the later text holds; the coordinator's amendments are in ${E}/COORDINATOR.md and what did not go as planned in ${E}/DISCLOSURES.md (25 items).

WHAT 3D-1 GAVE
Every row has the word 'not decided: not trained out'. The guard 'trained out' (protocol, 4.2) asks that an arm's training loss on 64 fixed windows falls by less than 5 % when its steps are doubled (a twin of seed 0 with twice the steps). By ${RUNS}/trained_out.json the main arm R, which every row reads, had the ratio 0.9474 from 2,000 to 4,000 steps and 0.9474 again from 4,000 to 8,000 (the line is 0.95), H 0.9619 and then 0.9442, N 0.9457 then 0.9555, Z 0.9420 then 0.9505, X 0.9443 then 0.9699, R0 0.9564, 2D-V 0.9702 then 0.9772, 2D-P 0.9711. No row called seeds 3 and 4. The two programs that turn the scores into words agree on every row. The two test eyes (6007 and 6008) were read once and their scores printed: they are SPENT, and are no unseen eyes for anything that follows.
The arms: R (the main arm: simulated eyes 6001 to 6005, depth physics drawn at random for every scan), H (trained on the physics family that the test uses: the ceiling), N (random tubes in the place of eyes, tube fields 7001 to 7005), Z (the instrument's stack as built), X (one fixed physics), R0 (R without tails), 2D-V and 2D-P (two 2D references). Eye 6006 and tube field 7006 set the thresholds. Three seeds an arm at 2,000 steps; where an arm was not trained out, three seeds at 4,000 steps and a twin of 8,000.
What it cost: the queue ran from 13:05:20 UTC on 5 December to 02:41:15 UTC on 6 December 2026 (13.6 hours) on four processors without a graphics card: 50 trainings, 42 threshold jobs, 43 jobs on the test eyes. A 3D training took 534 to 695 s for 2,000 steps, 1,113 to 1,369 s for 4,000 and 2,161 to 2,482 s for 8,000; a 2D reference 190 to 342 s, 320 to 328 s and 653 s (${RUNS}/queue.log).

THIS RUN prepares, for the owner, OPTIONS FOR A SECOND 3D EXPERIMENT ("3D-2"): what could be run next so that the questions that matter get an answer, what each option costs on this machine, what it could decide and how it could end undecided again. It designs options; it fixes no protocol and runs no training. The owner chooses; a protocol is written and attacked afterwards, in a run of its own.

WHAT NOBODY IN THIS RUN DOES
- Train, score or evaluate anything. NOBODY runs train.py, evaluate.py, rules.py, run_queue.py, freeze.py, print_scores.py or a making of the reading, in any form or copy. You read files. (A small script of your own that reads JSON and computes is welcome.)
- Tell a difference between two arms of 3D-1, or between an arm and a rule, as a finding, a trend or a hint. 3D-1 decided nothing. Its scores are open to you as a PILOT only: for the spread between seeds, for how a score moved between 2,000 and 4,000 steps, for the size of difference that a successor's rule must be able to see, and for what limited it. Wherever you use a number of 3D-1's test eyes, say that it is pilot information from an experiment that decided nothing.
- Propose to train the arms of 3D-1 further and read eyes 6007 and 6008 again as a test. Those eyes may serve a successor as threshold or development eyes, never as its test.
- Open what is closed: every file of the test eyes themselves and every network's answers on them (${H}/cache, ${H}/cache_few, the folders test_answers_own and test_answers_* of the runs); ${H}/runs_trial, ${H}/rules_trial.log, ${H}/kept_for_the_record and everything under ${N}/three_d/exp1_kept (trial runs of before the rule); every real picture, array or label of any data set; ${N}/octa/data; ${N}/octa/eval; everything under ${N}/octa/round3; ${E}/report (another run is writing the report of 3D-1 there: do not read it and do not write there, so that the two stay apart).
- Run or change anything in ${E}/reading/a, ${E}/reading/b, ${E}/reading/records or ${P}/power_of_the_rule.py: they are fixed by digests. Read them, or copy a file into your own folder and run the copy there.
- Change the repository /home/user/vivarium_eye_vessels or any git branch or worktree. The worktrees named below are read only for you.

OPEN TO READ: the three fixed texts, COORDINATOR.md, DISCLOSURES.md, the harness's code, README.md and DEPARTURES.md (${H}), the volume maker of 3D-1 (${E}/volumes: README.md, DEPARTURES.md, its code), ${E}/gate/gate.json and gate/report.md, the frozen records of the queue (${RUNS}: trained_out.json, scores.json, scores_second.json, freeze.json, queue.log, rules/rules.json, makings/making_1.json, and of every run record.json and log.jsonl), ${E}/report_printed_0248.txt (what the fixed printer printed), ${E}/reading/records/FORMAT.md and ${E}/reading/SILENCES.md, the plan for three dimensions of 5 December (${N}/three_d/spec_truth/inputs/plan_of_the_judge.md) and the specification of the truth volume (${N}/three_d/spec_truth/truth_volume_spec.md).

THE PACKAGE, AS IT STANDS (read only)
The repository's development branch holds the grown arteries and veins and the OCTA instrument (the package's CLAUDE.md, which you were given, describes both). Two things are being built on side branches and are not merged: the capillary beds in depth (its checked head is the worktree ${N}/wt/port_base; its merge with the instrument is in work in ${N}/wt/merge_port, where files may be in conflict: prefer port_base for the capillary code) and the truth volume of an OCTA data set (${N}/wt/truth_volume: octa/truth.py with truth.volume(...), and a data set that writes it). What two scouts found when they first ran the instrument on eyes grown by the capillary code stands in ${N}/merge_port/contact.json (times and memory of a scene). The volumes of 3D-1 were made by scratch code that is not in the package (${E}/volumes), on eight prototype eyes that are not the package's. Seeds 6001 to 6008 and 9000 to 9023 are taken: a successor names other seeds.

MACHINE AND PLACES
- Four processors shared with three other runs, 15 GB of memory, no graphics card, about 10 GB of free disk of which 8 GB must stay free. The session's machine can restart (it did twice on 5 December); the queue of 3D-1 ran detached and survived one restart.
- Your work goes under ${O} (make it) and nowhere else; it stays under 20 MB. Python: /opt/vev/bin/python -B, at nice -n 15, one process at a time. Read the clock (date -u) in the same step as any time you write. Foreground sleep is blocked.
- If a tool or a safeguard refuses something, do not work around it; say what was refused, in your result.

RULES FOR WHAT YOU WRITE
- Plain words, short sentences; a term of the field is explained once. No word about how the work was organised: no 'agent', no 'workflow', no name of an AI product; 'a reader', 'a designer', 'the coordinator' are the words.
- Invent nothing. Tell what is measured from what is assumed and from what is your judgement; give the file and the key of every number that you take from a file. Where something is not known, say that it is not known.
- Write your result IN FULL to the file that your task names before you return; the next stage reads that file.`

const STAGE = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    in_three_sentences: { type: 'string' },
    the_five_things_a_designer_must_know: { type: 'array', items: { type: 'string' } },
    files: { type: 'array', items: { type: 'string' } },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    not_known: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'in_three_sentences', 'the_five_things_a_designer_must_know', 'files', 'for_the_coordinator', 'not_known', 'refused_by_a_safeguard'],
}

const DESIGN = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    name: { type: 'string' },
    in_three_sentences: { type: 'string' },
    questions: { type: 'array', items: { type: 'string' } },
    machine_hours: { type: 'string', description: 'the hours of this machine from the first volume to the frozen scores, as a range, with what is in it' },
    what_must_be_built_first: { type: 'array', items: { type: 'string' } },
    how_it_could_end_undecided: { type: 'array', items: { type: 'string' } },
    what_the_owner_could_say_after: { type: 'string' },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'name', 'in_three_sentences', 'questions', 'machine_hours', 'what_must_be_built_first', 'how_it_could_end_undecided', 'what_the_owner_could_say_after', 'for_the_coordinator', 'refused_by_a_safeguard'],
}

const REVIEW = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    in_three_sentences: { type: 'string' },
    findings: { type: 'integer' },
    the_gravest_of_each_design: { type: 'array', items: { type: 'string' } },
    which_design_survives_best_and_why: { type: 'string' },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'in_three_sentences', 'findings', 'the_gravest_of_each_design', 'which_design_survives_best_and_why', 'for_the_coordinator', 'refused_by_a_safeguard'],
}

const MEMO = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    memo_file: { type: 'string' },
    recommendation_in_two_sentences: { type: 'string' },
    options: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, in_one_sentence: { type: 'string' }, machine_hours: { type: 'string' }, decides: { type: 'string' }, main_risk: { type: 'string' } }, required: ['name', 'in_one_sentence', 'machine_hours', 'decides', 'main_risk'] } },
    questions_for_the_owner_with_defaults: { type: 'array', items: { type: 'string' } },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'memo_file', 'recommendation_in_two_sentences', 'options', 'questions_for_the_owner_with_defaults', 'for_the_coordinator', 'refused_by_a_safeguard'],
}

const CHECK = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    verdict: { type: 'string', enum: ['the memo may go to the owner', 'the memo may go to the owner once the listed points are mended', 'not yet'] },
    in_three_sentences: { type: 'string' },
    numbers_traced: { type: 'integer' },
    numbers_that_did_not_trace: { type: 'array', items: { type: 'string' } },
    sentences_that_tell_a_difference_of_3d_1_as_a_finding: { type: 'array', items: { type: 'string' } },
    points_left: { type: 'array', items: { type: 'string' } },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'verdict', 'in_three_sentences', 'numbers_traced', 'numbers_that_did_not_trace', 'sentences_that_tell_a_difference_of_3d_1_as_a_finding', 'points_left', 'for_the_coordinator', 'refused_by_a_safeguard'],
}

// ---------------------------------------------------------------------------------------------
phase('Understand')

const READERS = [
  {
    key: 'texts',
    task: `YOUR TASK: WHAT THE FIXED TEXTS SAY FOLLOWS. Your folder: ${O}/texts. Read the protocol, both addenda and the coordinator's amendments whole. Write ${O}/texts/what_follows.md, every point with the file, the section and the words quoted exactly (search the file for them before you write them down):
1. What follows from the word 'not decided: not trained out', for each row and as a whole: section 5's table (its column of what follows), 4.2, addendum 1 on R0 and on stage R, addendum 2, the amendments. What may be written into the package after which word (the truth volume; a signal volume; the stack as built), and which of these conditions hold today, read to the letter (for example: does 'stage S has not failed S1' hold when S1 is not decided?). Where the texts are silent, say that they are silent.
2. What the texts say is NEVER done, and what they say about doing something again: more steps, more seeds, the test eyes a second time, a change of the rule after scores were seen.
3. What the texts hold about a later stage (stage R on real volumes; a second experiment), and what of 3D-1 such a stage takes over: weights, thresholds, the split of the eyes, the rules.
4. What the texts themselves name as limits of 3D-1 that a successor could lift: the number of eyes and of vessels in the test eyes, the assumed physics, the 2D references that see 4.5 times the A-scans, the tube fields and the word 'anatomy' (the gate's result on it: ${E}/gate/gate.json), the largest vessel, the prototype eyes.
5. The guard 'trained out' as it is written: what it reads, when it was fixed and why (amendment A10 and the finding behind it), and whether the texts foresaw that an arm might not be trained out at 4,000 steps either, and what they ask then.
Write your result in full to ${O}/texts.json and return the summary asked for. About forty minutes.`,
  },
  {
    key: 'dynamics',
    task: `YOUR TASK: HOW THE TRAININGS OF 3D-1 RAN, from their own records. Your folder: ${O}/dynamics. You read the TRAINING SIDE only: of every run under ${RUNS} the files record.json (its keys curve, loss_first, loss_last, fixed_windows_lumen_loss, steps, rate, seconds, seconds_a_step_median, started, finished) and log.jsonl (the losses every 50 steps), ${RUNS}/trained_out.json and queue.log, and the harness's train.py, nets.py and data.py for the schedule of the rate, the batch, the window and the network. You do NOT open scores.json, a making or any answers.
Write ${O}/dynamics/how_they_trained.md and a script ${O}/dynamics/curves.py that anybody can run again (it writes ${O}/dynamics/curves.json and, with matplotlib, one figure of the training loss against steps for every arm with its twins, ${O}/dynamics/curves.png):
1. For every arm: the loss of the guard at 2,000, 4,000 and 8,000 steps of seed 0, the ratios, and the lumen loss along each run (the three seeds, the twins). How does the loss fall with the steps: is a power of the steps a fair description, and what would it give at 16,000 and at 32,000 steps? Say how uncertain that is: one run an arm at 8,000, and a schedule that is stretched with the steps.
2. THE GUARD ITSELF. What exactly does the schedule do when the steps are doubled (train.py)? With a schedule that is stretched, can the line of 5 % on doubling be met at all at a length that this machine can run, for R and for H? What would the line have had to be for the arms as they trained? How much of a ratio is noise: hold the ratio of seed 0 against what the other seeds' losses at the same step say about the spread of such a loss (the guard has one run a step count).
3. What the guard is for (protocol 4.2: a difference between two arms after the same number of steps can be a difference in how far each has come), and at least four other ways to serve that purpose, each with what it costs and how it can mislead: a much longer training with a rate that ends near nothing; a line on the loss of the threshold eye and not of the training side; holding the DIFFERENCE between two arms still when the steps are doubled, on the threshold eye; early stopping by the threshold eye; reading every row at two lengths and giving a word only where both agree.
4. The cost: seconds a step by arm (3D and 2D), with how much the load of the machine moved them; from that the hours of a training of 8,000, 16,000 and 32,000 steps, and of the threshold and test jobs.
Write your result in full to ${O}/dynamics.json and return the summary asked for. About fifty minutes.`,
  },
  {
    key: 'pilot',
    task: `YOUR TASK: THE SCORES OF 3D-1 AS A PILOT. Your folder: ${O}/pilot. 3D-1 decided nothing, and you do not decide anything from it. You read its frozen scores to learn what a successor's rule must be able to see: ${RUNS}/scores.json (find its layout first: per run, per threshold set, per score, per volume), ${RUNS}/rules/rules.json, ${RUNS}/makings/making_1.json (the comparisons of every row at 4,000 and at 2,000 steps: d_i, mean, standard deviation, margin, bound, the tests, what a 'no' would have caught), ${E}/report_printed_0248.txt, FORMAT.md for where a score stands, and section 5 of the protocol with the addenda for the margins (0.02 and 0.05) and the three tests on the d_i.
Write ${O}/pilot/what_a_successor_must_see.md and a script ${O}/pilot/spread.py that anybody can run again:
1. For every score that a row reads (L and U in the rows all and capillary, K2 in both forms, P on the three labels): the spread between the three seeds of an arm, at 2,000 and at 4,000 steps, and the spread between the two test eyes and between the scans of an eye. Which is the larger source of spread: the seed, the eye or the scan?
2. For every deciding difference: its standard deviation over the seeds beside the margin that its test asks. With the test as it is written (counts, stays, within: read them in the text), how many seeds, and how many test eyes, would a successor need so that a difference of the size of the margin is seen nine times in ten? Use the logic of ${P}/power_of_the_rule.py: read it, and if you want to run it, copy it into your folder and run the copy.
3. How much did each score of an arm move from 2,000 to 4,000 steps, beside the spread between its seeds? (This says whether the length of training matters for the scores at all, which the guard could not say.) And did the DIFFERENCES that the rows read move from 2,000 to 4,000 steps by more than their spread? Give the numbers as pilot information; do not say which arm is better.
4. What limited 3D-1 apart from the guard, by the numbers: two test eyes; about 32 vessels for the kind of vessel (K2: how many runs of vessel does a test eye hold, by the scores' own counts if they hold them); thresholds from one eye; scores that were no number in some volumes (count them).
5. Which rows could a successor NOT decide even with trained-out arms, because the spread is too large for their margins at any number of seeds that this machine can train? Say so plainly.
Write your result in full to ${O}/pilot.json and return the summary asked for. About fifty minutes.`,
  },
  {
    key: 'package',
    task: `YOUR TASK: WHAT THE PACKAGE CAN SUPPLY FOR A SECOND EXPERIMENT, AND WHAT IS MISSING. Your folder: ${O}/package. Read only; run nothing that grows an eye for more than two minutes or takes more than 2 GB (the numbers of the scouts are enough: ${N}/merge_port/contact.json).
Write ${O}/package/what_it_can_supply.md:
1. EYES. What an eye of the package is once the capillary code is merged (${N}/wt/port_base: retina/capillaries.py, wiring.py, fields.py and their documents under docs/): how a field of 3 mm of an eye is grown and written as a network of the exchange format, what it costs in seconds and memory by the scouts' numbers, which fields can be built, and what is known to be unlike real eyes (docs/model.md of that worktree, its sections on what is not modelled and on the capillary beds). How do the prototype eyes of 3D-1 (${E}/volumes/README.md says where they came from) differ from these?
2. TRUTH. What ${N}/wt/truth_volume gives (octa/truth.py: the arrays of truth.volume, their grid, the rule of a voxel, what the data set writes for a scene) and how it differs from the voxel truth of 3D-1 (${E}/truth and the protocol's rule of a vessel voxel): could a successor take its truth from the package's code, and what would have to be checked first? What the specification of the truth volume says is still to be built (its packages F and G).
3. SIGNAL. The package writes no OCTA volume: the instrument computes depth cells for every A-scan and writes pictures of slabs. What did the volume maker of 3D-1 add to make a volume with depth physics (${E}/volumes: README.md, DEPARTURES.md, the families of physics), how long did a volume take, and what would it take to make such volumes from networks that the package grows: which inputs does that code read, which of them are of the prototype's format and not of the exchange format?
4. THE HARNESS. What does the harness of 3D-1 assume about its inputs (${H}/README.md: the cache, the split, the names of the eyes and tube fields, places.py) that a successor with other eyes, more eyes or another grid would have to change, and what can stay as it is (the two scorers, the freeze, the queue, the reading)? What is frozen by digest and tied to 3D-1 alone?
5. A TIMETABLE OF DEPENDENCE: what a successor on the package's own eyes has to wait for (the merge of the capillary code, the truth volume, a pilot of sizes and times), and what it could start with today.
Write your result in full to ${O}/package.json and return the summary asked for. About fifty minutes.`,
  },
]

const understood = await parallel(READERS.map(r => () =>
  agent(`${COMMON}\n\n${r.task}`, { label: `understand:${r.key}`, phase: 'Understand', schema: STAGE })))
const got = Object.fromEntries(READERS.map((r, i) => [r.key, understood[i]]))
const missing = READERS.filter(r => !got[r.key]).map(r => r.key)
if (missing.length > 1) return lost('understand:' + missing.join(','), { got })
if (missing.length) log(`A reader returned nothing: ${missing[0]}. The designers are told that this part was not read.`)

const READ = `WHAT FOUR READERS ESTABLISHED (read each file whole before you design; where a reader returned nothing its file is missing, and you say what you could therefore not take into account${missing.length ? ': MISSING HERE: ' + missing.join(', ') : ''}):
- ${O}/texts/what_follows.md (result ${O}/texts.json): what the fixed texts of 3D-1 say follows, what is never done, what a later stage takes over.
- ${O}/dynamics/how_they_trained.md (result ${O}/dynamics.json; figure ${O}/dynamics/curves.png): how the losses fell with the steps, whether the guard's line can be met, other ways to serve the guard's purpose, seconds a step.
- ${O}/pilot/what_a_successor_must_see.md (result ${O}/pilot.json): the spread of the scores as a pilot, the seeds and eyes that a rule needs, what limited 3D-1 beside the guard.
- ${O}/package/what_it_can_supply.md (result ${O}/package.json): eyes, truth, signal and harness: what the package can supply and what is missing.`

// ---------------------------------------------------------------------------------------------
phase('Design')

const ANGLES = [
  {
    key: 'smallest',
    name: 'the smallest change',
    brief: `YOUR ANGLE: THE SMALLEST CHANGE THAT CAN DECIDE. Keep what 3D-1 built: its questions or the most important of them, its volume maker, its harness, its two scorers, its reading. Change only what made it end undecided, and what the readers show would make it end undecided again: the length of training, the guard, the number of seeds, and new unseen test eyes from the same prototype generator (name how many, and say what stands in the way of making them). Your design must be runnable soonest.`,
  },
  {
    key: 'package',
    name: 'on the package\'s own eyes',
    brief: `YOUR ANGLE: THE EXPERIMENT ON THE PACKAGE'S OWN EYES AND TRUTH. The owner's product is the package, and 3D-1 ran on prototype eyes and scratch code. Design the experiment that runs on eyes grown by the package once the capillary code is merged, with the truth volume from the package's code, more eyes than eight, and the questions that then matter most. Say exactly what has to be built and merged first, in which order, and what the experiment could start with before all of it stands. Its result would be a result about what the package writes.`,
  },
  {
    key: 'question',
    name: 'question first',
    brief: `YOUR ANGLE: THE QUESTION FIRST. The owner's claim is that simulated truth is most useful in three dimensions, where people can hardly label. Which ONE or TWO questions, answered clearly, would bear on that claim most, and which of the seven rows of 3D-1 are side questions that cost training time and seeds? Design the experiment around those one or two, with the power to decide them: as many seeds and test eyes as the pilot says are needed, a training length that is settled BEFORE the rule is fixed (for example by a stage of its own on training and threshold eyes alone, which never touches a test eye), and a rule that cannot end undecided for the reason that 3D-1 did. Say what you leave out and what is lost with it.`,
  },
]

const designs = await parallel(ANGLES.map(a => () =>
  agent(`${COMMON}

${READ}

YOUR TASK: ONE DESIGN FOR A SECOND 3D EXPERIMENT. You work apart from two other designers and do not read their folders (${ANGLES.filter(b => b.key !== a.key).map(b => O + '/design_' + b.key).join(', ')}). Your folder: ${O}/design_${a.key}.
${a.brief}
Write ${O}/design_${a.key}/design.md, at most four pages, in this order:
1. IN BRIEF: what is asked, of what, and what it costs, in five sentences.
2. THE QUESTIONS, each as one comparison between named arms with its score, its margin and what a pass and a fail would mean in plain words. For each: why this one, and what the pilot says about whether it can be decided at all.
3. THE EYES: how many to train on, to set thresholds on and to test on; where they come from; their seeds (not 6001 to 6008, not 9000 to 9023); why the test eyes are unseen; what the two spent eyes of 3D-1 may still be used for.
4. THE TRAINING: the network, the steps, the schedule, the seeds; and HOW IT IS KNOWN, BEFORE ANY TEST EYE IS READ, THAT A DIFFERENCE BETWEEN TWO ARMS IS NOT A DIFFERENCE IN HOW FAR EACH HAS COME. If you keep a guard of the kind of 3D-1, show from the readers' numbers that it can be met; if you replace it, say by what, what the replacement can miss, and when it is checked.
5. THE RULE: what is fixed in writing before any training, what is read when, who reads it (two programs written apart, as in 3D-1, or what else), and every way in which the experiment can still end with 'not decided', each with how likely you judge it and what would then have been learned all the same.
6. THE COST, as a table: volumes to make, trainings by arm, seed and steps, threshold and test jobs, each with seconds from the readers' numbers; the sum in hours of this machine, as a range; the disk it needs (8 GB must stay free of about 10); what a restart of the machine would cost; what has to be BUILT before the first training, by whom it would be checked, and how long that takes.
7. WHAT THE OWNER COULD SAY AFTER IT, in one paragraph for a pass and one for a fail, in words that a reviewer from ophthalmic imaging and one from machine learning would both let stand; and what the owner could still NOT say (everything is simulated; the depth physics are assumed; stage R on real volumes waits for data).
8. WHAT YOU ARE LEAST SURE OF: three points, the gravest first.
Take every number from the readers' files or from the files they name, with file and key. Do not design by the scores of 3D-1 beyond what the rules above allow, and say where you used them.
Write your result in full to ${O}/design_${a.key}.json and return the summary asked for. About sixty minutes.`, { label: `design:${a.key}`, phase: 'Design', schema: DESIGN })))
const made = ANGLES.filter((a, i) => designs[i])
if (made.length < 2) return lost('design', { got, designs })
if (made.length < ANGLES.length) log(`A designer returned nothing: ${ANGLES.filter((a, i) => !designs[i]).map(a => a.key).join(', ')}. The judge has ${made.length} designs.`)

const DESIGNS = `THE DESIGNS (${made.length}), each by a designer who worked apart:
${made.map(a => `- ${a.name}: ${O}/design_${a.key}/design.md (result ${O}/design_${a.key}.json)`).join('\n')}`

// ---------------------------------------------------------------------------------------------
phase('Judge')

const LENSES = [
  {
    key: 'validity',
    brief: `YOUR LENS: WOULD ITS ANSWER BE TRUE? For each design: can it end undecided for the reason that 3D-1 did, or for a new one that its designer did not see? Is the way it settles 'how far each arm has come' sound, or can two arms differ in it unnoticed? Does anything of 3D-1's test eyes shape its rule in a way that makes its test easier to pass (a margin chosen after seeing the differences; a question dropped because its pilot numbers looked bad; a question kept because they looked good)? Are its test eyes truly unseen, and are there enough of them and enough vessels in them for what it claims? Does a pass mean what the design says it means, given that the depth physics are assumed and the eyes simulated: what would a sceptic from ophthalmic imaging say, and one from machine learning (the size of the network, the baselines, the thresholds, the seeds)? Is something that the fixed texts of 3D-1 call 'never done' done here under another name?`,
  },
  {
    key: 'feasibility',
    brief: `YOUR LENS: CAN IT BE RUN HERE, AND WHEN? For each design: compute its hours again yourself from the seconds in ${RUNS}/queue.log and the readers' files; are the designer's hours right, and what did the designer leave out (making the volumes, the threshold and test jobs, the second scorer, twins, a second try, the building and checking of what is new)? Does it fit the disk (8 GB must stay free of about 10; what did 3D-1's folder weigh, by ${H}/README.md and DEPARTURES.md) and the memory? What does a restart of the machine cost it? What has to be built first, how long did things of that kind take in 3D-1 (the coordinator's notes of times in ${E}/COORDINATOR.md and DISCLOSURES.md say how long the protocol, the gates and the mends took), and what does it wait for that is not in its hands (the merge of the capillary code, the truth volume)? Which design gives the owner an answer soonest, and which gives the answer that is worth most?`,
  },
]

const reviews = await parallel(LENSES.map(l => () =>
  agent(`${COMMON}

${READ}

${DESIGNS}

YOUR TASK: ATTACK THE DESIGNS. You wrote none of them and change none. Your folder: ${O}/review_${l.key}.
${l.brief}
Open the files that a design leans on and check its numbers against them. Write ${O}/review_${l.key}/findings.md: for each design its findings, the gravest first, each with the place in the design, what the files or the texts say (file, key or section, the words), and what would mend it; then which parts of which design you would keep, and what a design that takes the best of all would look like in ten lines. Default to doubt: where you cannot show that a claim of a design holds, say that it is not shown.
Write your result in full to ${O}/review_${l.key}.json and return the summary asked for. About fifty minutes.`, { label: `review:${l.key}`, phase: 'Judge', schema: REVIEW })))

const REVIEWS = `WHAT TWO REVIEWERS FOUND, each alone:
${LENSES.map((l, i) => reviews[i] ? `- ${l.key}: ${O}/review_${l.key}/findings.md (result ${O}/review_${l.key}.json)` : `- ${l.key}: THE REVIEWER RETURNED NOTHING; that lens was not applied, and the memo says so`).join('\n')}`

const memo = await agent(`${COMMON}

${READ}

${DESIGNS}

${REVIEWS}

YOUR TASK: THE OPTIONS FOR THE OWNER. You are the judge: you wrote no design. Your folder: ${O}/memo. Read the readers' files, every design and both lists of findings; open the files behind every number that you take over.
1. ${O}/memo/judgement.md: for each design what holds and what does not, by the findings; a score from 1 to 5 on each of: can it decide (5 = it cannot end undecided for a reason that is known today); is its answer worth having for the owner's claim; hours until an answer; how much must be built first; how well a sceptic's objections are met. Then the design that you would run, which may take parts of several, written out in one page: questions, eyes, training with the way it settles how far each arm has come, the rule, the cost in hours as a range, what must be built first.
2. ${O}/memo/options_for_the_owner.md, AT MOST 450 WORDS, the whole before the parts: one paragraph on where 3D-1 left things (it could not decide, and why, in two sentences); then two or three OPTIONS, each with a name in plain words, what it would do in two sentences, what it costs (hours of the machine as a range, and what must be built first), what it could decide and its main risk; then YOUR RECOMMENDATION with its reason in three sentences; then at most three QUESTIONS for the owner, each with the default that holds if the owner does not answer. No number that is not needed. No sentence tells a difference between arms of 3D-1 as a finding. 'Doing nothing more in 3D for now, and putting the time into the package' is a possible option: weigh it honestly.
3. ${O}/memo/numbers.md: every number of the memo with its file and key, or the computation that gives it.
Write your result in full to ${O}/memo.json (memo_file: the path of options_for_the_owner.md) and return the summary asked for. About fifty minutes.`, { label: 'judge:memo', phase: 'Judge', schema: MEMO })
if (!memo) return lost('judge:memo', { got, designs, reviews })

const check = await agent(`${COMMON}

YOUR TASK: THE LAST CHECK BEFORE THE OPTIONS GO TO THE OWNER. You wrote none of it and change none of it. Your folder: ${O}/check. The memo: ${O}/memo/options_for_the_owner.md, with ${O}/memo/judgement.md and ${O}/memo/numbers.md; behind it the designs (${made.map(a => O + '/design_' + a.key + '/design.md').join(', ')}), the reviewers' findings (${LENSES.map(l => O + '/review_' + l.key + '/findings.md').join(', ')}) and the readers' files under ${O}.
1. NUMBERS: trace every number of the memo to a file and its key, or compute it again (the hours from the seconds in ${RUNS}/queue.log). List each; list those that do not trace.
2. THE WORD OF 3D-1: is it told right (every row 'not decided: not trained out'; the guard and its line; the test eyes spent)? Find every sentence of the memo and of the judgement that tells a difference between two arms of 3D-1, or between an arm and a rule, as a finding, a trend or a hint: each is a point, and one in the memo makes the verdict 'not yet'.
3. THE RECOMMENDATION: does it follow from the judgement, and does the judgement follow from the findings? Is a finding that a reviewer marked as grave answered, or passed over? Would the recommended experiment be able to end undecided for a reason that the memo does not name?
4. THE OPTIONS: are they real alternatives, each told fairly, with its cost and its risk; is 'nothing more in 3D for now' weighed honestly?
5. Read the memo as the owner will: a scientist who wants the whole before the parts. Is anything in it that only someone who has read the protocol could follow? Is a term used that is not explained? Is it within 450 words?
Write your result in full to ${O}/check.json and return the summary asked for. About thirty minutes.`, { label: 'judge:check', phase: 'Judge', schema: CHECK })
if (!check) return lost('judge:check', { got, designs, reviews, memo })

return { understood: got, designs, reviews, memo, check, verdict: check.verdict }
}
