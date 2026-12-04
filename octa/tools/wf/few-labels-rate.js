export const meta = {
  name: 'few-labels-rate',
  description: 'E27b: the few-label test again with the fine-tuning no slower than the training from scratch, to take a suspected handicap of the pre-trained starts out of the comparison; rules fixed first, then an independent check',
  phases: [
    { title: 'Build', detail: 'the diagnosis from the existing records; a second addendum fixed before any training; the queue; tables beside the first test' },
    { title: 'Verify', detail: 'independent: the diagnosis, the guards, the numbers, the reading' },
  ],
}

const N = args.scratch
const E = N + '/octa/eval'
const D = E + '/few_dev'
const F = E + '/few_rate'
const NOTES = args.notes ? '\nNOTES FROM THE COORDINATOR (newer than everything above; where they differ, the notes hold)\n' + args.notes + '\n' : ''

const CONTEXT = `THE PROJECT
A Python package simulates the blood vessels of the healthy human retina and is being extended so that simulated OCT angiography (OCTA) pictures with exact labels can PRE-TRAIN machine-learning algorithms. Whether pre-training on such pictures helps is asked by a harness on real labels: ${E}/ (protocol.md; code/README.md; splits.json).

THE FIRST FEW-LABEL TEST (read it before anything else)
${D}/ : addendum.md (the rules, fixed before the first training: tests, starts, the k real labelled images, the constants of the training, the reading rule with its floors), code/ (fd_core.py, fd_guards.py, fd_plan.py, fd_run_one.py, fd_queue.py, fd_tables.py, fd_tests.py), runs/ (196 records when its queue has ended), results.md and results.json (its tables), log.md. An independent verifier of that test may still be at work under ${D}/verify or beside it: change nothing under ${D}/ and read what the verifier has written when you start and again before you write your answer.
What its first tables show (the builder's numbers; treat them as unchecked until the verifier's report is there): with no real label the project's simulated sets give the best start in three tests; with one real labelled image they lead in two; with twenty real images no pre-trained start is above training from scratch in any test; and on ROSE-1 superficial EVERY pre-trained start, the null set of random curves included, is below training from scratch at every k (k = 20: from scratch 0.761, 0.762, 0.761 in the three draws; the earlier simulator 0.756, 0.755, 0.756; the null set 0.749, 0.750, 0.750; the project's set g1s_units_svc 0.743, 0.744, 0.743).
THE SUSPICION that this experiment tests: the protocol trains from scratch at a learning rate of 0.002 and continues a pre-trained network at 0.0003, for the same number of steps (500 / 600 / 1,000 for k = 1 / 5 / 20). In the records of ROSE-1 superficial at k = 20 the pre-trained runs END at a higher training loss than the runs from scratch (0.52 to 0.56 against 0.51 to 0.53) and score lower on the very images they trained on (0.764 to 0.784 against 0.781 to 0.788), in the order in which they score on the validation part. If that holds over the records, a part of 'pre-training does not help at twenty labels' is a slower training, not a worse start. The coordinator read this from the records at 04:22 UTC on 4 December; nobody has checked it.
${NOTES}
RULES OF EVIDENCE
- The first test stands as it is, with its tables. This is a SECOND experiment with rules of its own, fixed in writing before its first training; its records are never pooled with the first test's, and its tables stand beside them. Say plainly that it was designed after the first test's numbers were seen, and what was seen.
- No composite score. Each test by itself; a difference beside the spread between draws.
- TEST PARTS STAY UNSEEN: Giarratano regions 31 to 55, the ROSE-1 test folders, OCTA-500 eyes 10451 to 10500 are not opened, read, listed or scored by anything here. Use the guards of the first test unchanged (fd_guards.py); scored images are the validation parts alone (Giarratano 22 to 30; ROSE-1 training folder 26 to 30; OCTA-500 10441 to 10450).
- The ROSE data are restricted (${N}/octa/restricted/README.txt): numbers only; no ROSE image or per-pixel array outside ${N}/octa/restricted/; no network trained on ROSE is kept on disk (the first test writes none; do the same).
- The validation parts of ROSE-1 and Giarratano are not clean for this project's PICTURES (the first addendum says why); say so beside every such number.
- The person who owns the project is 'the owner' and 'they'; an author of a paper is named, never called he or she. What a colleague found and nobody checked is passed on as unverified.

TOOLS AND RULES
- Python with PyTorch: ${E}/venv/bin/python -I (the only environment with PyTorch).
- ONE TRAINING AT A TIME ON THE WHOLE MACHINE. Your queue starts no training while any other process has PyTorch loaded (the first test's fd_queue.py shows how to wait; its verifier may train a little; a queue of another experiment, ${N}/octa/macula/transfer_by_trees, will want the machine from about 06:00 UTC and waits in the same way). Train at nice 5 with one thread; the queue is resumable: a record that is there is not made again. Everything else at nice 15.
- The machine has four cores and 15 GB of memory that many jobs share, and it was restarted once tonight: write the log entry of each step before the next.
- Write only under ${F}/ (your own sub-folder: build/ or verify/). Copy the code of the first test that you need into your folder and change the copy; say what you changed, line by line.
- Keep a running log (log.md in your folder). Read the clock (date -u) for every time you write down. Notes from the coordinator arrive as ${F}/NOTE_FROM_THE_COORDINATOR_<time>.md: look when you start and about every half hour.
- Put nothing that identifies a person or this project into any web request.`

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    answer_path: { type: 'string' },
    addendum_path: { type: 'string' },
    addendum_hash: { type: 'string' },
    diagnosis: { type: 'string', description: 'what the records of the first test say about the suspicion, over all tests, k and starts: final loss, score on the images trained on, the loss curves; with numbers' },
    variants: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, what: { type: 'string' }, why: { type: 'string' } }, required: ['name', 'what', 'why'] } },
    plan: { type: 'string', description: 'which cells were run under which variant, how many trainings, how long' },
    rows: { type: 'array', items: { type: 'object', properties: { test: { type: 'string' }, k: { type: 'string' }, start: { type: 'string' }, first_test: { type: 'string' }, this_test: { type: 'string' }, from_scratch: { type: 'string' }, minus_scratch_reads: { type: 'string' } }, required: ['test', 'k', 'start', 'first_test', 'this_test', 'from_scratch', 'minus_scratch_reads'] } },
    reading: { type: 'string', description: 'what the tables say by the rule: was the handicap real, and what remains of pre-training once it is gone' },
    my_reading_for_the_owner: { type: 'string' },
    changed_after_seeing_numbers: { type: 'array', items: { type: 'string' } },
    not_done: { type: 'array', items: { type: 'string' } },
  },
  required: ['answer_path', 'addendum_path', 'addendum_hash', 'diagnosis', 'variants', 'plan', 'rows', 'reading', 'my_reading_for_the_owner', 'changed_after_seeing_numbers', 'not_done'],
}

phase('Build')
const built = await agent(
  `${CONTEXT}

YOUR TASK: find out how much of 'pre-training does not help once twenty real labels are there, and hurts on ROSE-1 superficial' is the slower fine-tuning of the protocol, and what remains when it is taken out. Work in ${F}/build/.

1. THE DIAGNOSIS, from the records of the first test alone (no training): for every test, k and start the training loss at the end, the score on the k images trained on, the shape of the loss curve over the last fifth of the steps (still falling or flat), the threshold and the marked fraction, beside the same for training from scratch on the same draw. Does the suspicion hold in the records, where, and how strongly? Write it down with a table before you design anything.
2. THE RULES FIRST: ${F}/build/addendum.md, after the model of the first addendum and fixed before the first training (its SHA-256 into every record). It says: what was seen in the first test and when; the variants; which cells are run; the constants; the reading rule (the first test's, with its floors, unchanged); what is decided by which outcome. Design the variants yourself from the diagnosis; at least these two, so that the answer does not hang on one choice:
   - RATE: a pre-trained start continued at the learning rate of training from scratch (0.002), everything else as the first test;
   - LONG: a pre-trained start continued at the first test's rate (0.0003) for four times the steps, and training from scratch for four times the steps beside it (else the comparison is unfair the other way).
   And one control that shows what a rate does by itself: the first test's 'from scratch' at 0.0003. If the diagnosis shows that another thing differs between the two kinds of run (a schedule, a warm-up, weight decay, the augmentation), name it and say why you do or do not vary it.
   The cells: all four tests where the first test has them complete, k = 1, 5 and 20, the three draws of the first test (the same images, the same seeds), the starts of the first test (the null set, the earlier simulator, the two project sets). If the whole plan is more than about 90 minutes of queue, cut by rule and say so in the addendum: keep k = 1 and k = 20, and keep ROSE-1 superficial and Giarratano whole.
3. PLANTED TESTS of your copy of the code before the queue: with the first test's constants your copy gives the first test's record again for three cells (score to the last digit, or the difference explained); the guards refuse a test part and a validation image in training; a record under another addendum is refused.
4. THE QUEUE, resumable, waiting for every other queue; k = 20 first, so that the cells that matter most exist early.
5. THE TABLES, by code from the records: per test and k, for every start: the first test's number, each variant's number, training from scratch under the same variant, the differences on the same draw with the reading by the rule. Beside them the training loss at the end and the score on the images trained on, so that it is seen whether the handicap is gone.
6. ${F}/build/answer.md: the question, the diagnosis, the rules, the tables, what they say by the rule, what they cannot say (three draws; five to ten validation images; one small network of 118,305 parameters, for which pre-training may have little to give; the constants of this experiment were chosen after the first test was seen), everything you changed after seeing a number of THIS experiment, and your reading for the owner in plain words: with the handicap out, does pre-training on this project's simulated eyes help with few real labels, with many, on which labels, and where does it still hurt? Return the summary the schema asks for.`,
  { label: 'rate:build', phase: 'Build', schema: BUILD_SCHEMA },
)

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    stands: { type: 'array', items: { type: 'string' } },
    does_not_stand: { type: 'array', items: { type: 'string' } },
    faults: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['A', 'B', 'C'] }, fault: { type: 'string' }, evidence: { type: 'string' }, remedy: { type: 'string' } }, required: ['severity', 'fault', 'evidence', 'remedy'] } },
    verdict: { type: 'string', enum: ['the reading stands', 'the reading stands with limits', 'the reading does not stand'] },
    for_the_owner: { type: 'string' },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['report_path', 'stands', 'does_not_stand', 'faults', 'verdict', 'for_the_owner', 'not_checked'],
}

phase('Verify')
const verified = await agent(
  `${CONTEXT}

YOUR TASK: check, independently, a second few-label experiment that a colleague built: ${F}/build/ (addendum.md, answer.md, log.md, code/, runs/, tables). Their own summary (nobody checked it): ${JSON.stringify(built)}
You did not build it; assume that it has faults and that its summary says more than its numbers bear. Work in ${F}/verify/ (copy what you run; change nothing of the colleague's or of the first test's).

1. THE DIAGNOSIS again from the first test's records by code of your own: does a pre-trained run end at a higher loss and a lower score on its own training images than the run from scratch of the same draw, in which tests and k, by how much?
2. THE RULES WERE FIXED FIRST: the addendum's hash in every record; the time of the addendum against the first training; the colleague's list of what changed after a number was seen against the log.
3. THE GUARDS: no test part opened, listed or scored (read the code; run the guards against planted paths); the scored images are exactly the validation parts; no network trained on real images was kept on disk.
4. THE COPY OF THE CODE: the colleague's copy against the first test's code, line by line: is the learning rate (and the number of steps) the only thing that differs between a variant and the first test, and between a pre-trained run and its run from scratch within a variant?
5. THE NUMBERS: the tables again from the records by code of your own; three cells trained again in the queue's manner (one training at a time on the machine: wait for every other queue) and held against their records; the reading of every cell by the addendum's rule.
6. TRY TO BREAK THE READING: is a gain that appears under a variant a gain of the start, or of a threshold (the thresholds chosen on the k images, the marked fraction), or of one validation image (per-image scores)? Does training from scratch gain as much from the variant as the pre-trained starts do (then nothing is learnt about the starts)? Is the control (from scratch at the low rate) what the suspicion predicts?
Write ${F}/verify/report.md and return the summary the schema asks for, with a paragraph in plain words for the owner: what the two experiments together say about pre-training on the project's simulated eyes.`,
  { label: 'rate:verify', phase: 'Verify', schema: VERIFY_SCHEMA },
)

return { built, verified }
