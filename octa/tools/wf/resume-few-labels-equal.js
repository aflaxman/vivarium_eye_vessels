export const meta = {
  name: 'few-labels-equal',
  description: 'E27c: what pre-training on simulated eyes is worth with one, five and twenty real labels when both arms are trained at the same rate, on the test whose validation part is clean; rules fixed first, then an independent check',
  phases: [
    { title: 'Build', detail: 'a third addendum fixed before any training; start crossed with rate; second trainings of every start; tables beside the two earlier experiments' },
    { title: 'Verify', detail: 'independent: the rules, the guards, the numbers, the reading as the rule gives it' },
  ],
}

const ARGS = {
 "scratch": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad",
 "notes": "1. Written by the coordinator at 07:40 UTC on 4 December; stamp your own log by the clock (date -u).\n2. On OCTA-500 every start of the first test already has a second saved training in octa/eval/weights (g1_units_inner, g1lumen_units_inner: s0 and s1; the earlier simulator 'kreitner' and the null set 'nullcurves': s0, s1 and s2). Find out from the first test's records which training it used (init_weights.pretraining_seed) and take the next one as the second; no pre-training has to be made for OCTA-500. A further saved network kreitnerstroke__octa500_3m__unet__s0.pt exists (the earlier simulator's pictures with labels drawn as strokes, one training): the first test's check asked for it in the final comparison; make it a further arm on OCTA-500 at both rates if the budget allows, and say that it has one training.\n3. The budget of the queue is about 180 minutes in all. Order of what is kept when you cut, by a rule that the addendum states: (a) OCTA-500, k = 1, 5, 20, three draws, scratch and the four starts at both rates, first training; (b) the second training of each of the four starts in the same cells; (c) the stroke-label arm; (d) the cells on ROSE-1 superficial and Giarratano that make the second experiment's tables whole.\n4. The other queue (octa/macula/transfer_by_trees/build) had 14 of 43 jobs done at 07:14 and trains until about 09:30; take turns with it job by job. A training of the first test took 26 to 63 s.\n5. Nothing about the size of the network belongs to this experiment: a larger network is asked in an experiment of its own afterwards. Use the first test's network (unet, 118,305 parameters).\n6. The machine: load 3 to 4 on four processors; builders of package code run tests at nice 15."
}

const N = ARGS.scratch
const E = N + '/octa/eval'
const D = E + '/few_dev'
const F = E + '/few_rate'
const Q = E + '/few_equal'
const NOTES = ARGS.notes ? '\nNOTES FROM THE COORDINATOR (newer than everything above; where they differ, the notes hold)\n' + ARGS.notes + '\n' : ''

const CONTEXT = `THE PROJECT
A Python package simulates the blood vessels of the healthy human retina and is being extended so that simulated OCT angiography (OCTA) pictures with exact labels can PRE-TRAIN machine-learning algorithms. Whether pre-training on such pictures helps is asked by a harness on real labels: ${E}/ (protocol.md; code/README.md; splits.json).

THE TWO EARLIER FEW-LABEL EXPERIMENTS (read them before anything else; change nothing under their folders)
1. ${D}/ : the first test. addendum.md (rules fixed before its first training: tests, starts, the k real labelled images, the constants, the reading rule with its floors), code/ (fd_core.py, fd_guards.py, fd_plan.py, fd_run_one.py, fd_queue.py, fd_tables.py, fd_tests.py), runs/ (196 records), results.md and results.json, and its independent check verify/few_verify.md. A pre-trained network was continued at a learning rate of 0.0003 and training from scratch ran at 0.002, for the same steps (500 / 600 / 1,000 for k = 1 / 5 / 20).
2. ${F}/ : the second experiment, on that difference of rates. build/addendum.md, build/answer.md, build/results.md and results.json, build/code/ (the first test's code with the steps and the rate of a run taken from a plan: fd_plan.numbers), build/runs/ (83 records); its independent check: verify/log.md, closing entry 'THE FINDINGS' (sections F0 to F11), with verify/code and verify/out. Verdict of the check: 'the reading stands with limits'.
What the two say together, in the words of the second check: with twenty real labelled images pre-training gives nothing that can be read, whichever way the rates are made equal (ROSE-1 superficial and Giarratano). The difference of rates is by itself worth about one point of Dice at twenty labels (training from scratch at 0.0003 against 0.002: -0.0098 on both tests) and several points on Giarratano with one label in the other direction (the low rate protects what a pre-trained network knows: +5.8 and +5.9 points for the project's sets at 0.0003 became +1.8 and +1.1 with both arms at 0.002). And: THE FEW-LABEL GAINS OF THE FIRST TEST ON OCTA-500 (2.5 and 1.6 points with one and five labels for the project's sets; the earlier simulator of Kreitner et al. 2024 nearly as much), which are the cleanest evidence that the simulated eyes are worth something, are differences between a start at 0.0003 and training from scratch at 0.002 and HAVE NEVER BEEN MEASURED WITH BOTH ARMS AT THE SAME RATE. Nowhere at equal rates has a set of the project been shown to be a better start than the earlier simulator or than random curves, apart from one cell. Only one training of some starts exists.
${E}/FOR_THE_FINAL_COMPARISON.md, items 6 to 8, holds what the second experiment asks of any later comparison.
${NOTES}
RULES OF EVIDENCE
- The two earlier experiments stand as they are. This is a THIRD experiment with rules of its own, fixed in writing before its first training; its records are never pooled with theirs, and its tables stand beside them. Say plainly that it was designed after their numbers were seen, and what was seen.
- No composite score. Each test by itself; a difference beside the spread between draws, beside its range when one validation image is left out, and beside what two trainings of one start lie apart.
- A reading is worded as the rule that was fixed beforehand gives it. A description that goes further is marked as a description. The second check found three sentences that said more than the rule: do not repeat that.
- TEST PARTS STAY UNSEEN: Giarratano regions 31 to 55, the ROSE-1 test folders, OCTA-500 eyes 10451 to 10500 are not opened, read, listed or scored by anything here. Use the guards of the first test unchanged (fd_guards.py); scored images are the validation parts alone (Giarratano 22 to 30; ROSE-1 training folder 26 to 30; OCTA-500 10441 to 10450).
- The ROSE data are restricted (${N}/octa/restricted/README.txt): numbers only; no ROSE image or per-pixel array outside ${N}/octa/restricted/; no network trained on ROSE is kept on disk, and none trained on any real image is kept either. A network trained on simulated pictures alone may be kept (${E}/weights holds those of the first test).
- The validation part of OCTA-500 is clean for the project's pictures; those of ROSE-1 and Giarratano are not (the first addendum says why): say so beside every such number.
- The person who owns the project is 'the owner' and 'they'; an author of a paper is named, never called he or she. What a colleague found and nobody checked is passed on as unverified.

TOOLS AND RULES
- Python with PyTorch: ${E}/venv/bin/python -I (the only environment with PyTorch).
- ONE TRAINING AT A TIME ON THE WHOLE MACHINE. Your queue starts no training while any other process has PyTorch loaded (fd_queue.py of the earlier experiments shows how to wait). Another queue, ${N}/octa/macula/transfer_by_trees/build, trains until about 09:30 UTC (jobs of about 200 s) and waits in the same way: take turns with it (after each job of yours let it have the next turn; the second check's log shows how its queue did that). Train at nice 5 with one thread; the queue is resumable: a record that is there is not made again. Everything else at nice 15.
- The machine has four cores and 15 GB of memory that many jobs share; three processes that ran away were killed by the kernel tonight. No process of yours passes 2 GB; anything that could (a probe with unusual values, a changed copy of code) runs as ( ulimit -v 6000000; timeout 600 ... ). The machine was restarted once tonight: write the log entry of each step before the next.
- Write only under ${Q}/ (your own sub-folder: build/ or verify/) and, for a second training of a start on simulated pictures, under ${E}/weights with a new file name that no file there has. Copy the code that you need into your folder and change the copy; say what you changed, line by line. The copy of the second experiment (${F}/build/code) already takes steps and rate from a plan.
- The harness refuses a file named report.md from you: your findings go into your log (a closing entry) and into what you return.
- Keep a running log (log.md in your folder). Read the clock (date -u) in the same step as every time you write down. Notes from the coordinator arrive as ${Q}/NOTE_FROM_THE_COORDINATOR_<time>.md: look when you start and about every half hour.
- Put nothing that identifies a person or this project into any web request.`

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    answer_path: { type: 'string' },
    addendum_path: { type: 'string' },
    addendum_hash: { type: 'string' },
    design: { type: 'string', description: 'the cells that were run: tests, k, draws, starts with their trainings, rates, steps; how many trainings, how long; what was cut by which rule' },
    second_trainings: { type: 'string', description: 'which starts have two trainings, which were made here and how, and what two trainings of one start lie apart before any label and after k labels' },
    rows: { type: 'array', items: { type: 'object', properties: { test: { type: 'string' }, k: { type: 'string' }, start: { type: 'string' }, both_fast: { type: 'string', description: 'start minus scratch, both at 0.002: mean and spread over draws, per draw, range without one image, reading' }, both_slow: { type: 'string', description: 'the same with both at 0.0003' }, first_test_unequal: { type: 'string', description: 'the first test: start at 0.0003 minus scratch at 0.002' }, reads: { type: 'string', description: 'what the rule gives: up, down, nothing, or it depends on the rate' } }, required: ['test', 'k', 'start', 'both_fast', 'both_slow', 'first_test_unequal', 'reads'] } },
    between_starts: { type: 'string', description: 'at equal rates: the project sets against the earlier simulator and against random curves, by the rule' },
    reading: { type: 'string', description: 'what the tables say by the rule fixed beforehand, and nothing more' },
    description_beyond_the_rule: { type: 'string', description: 'what you would say beyond the rule, marked as a description' },
    for_the_owner: { type: 'string' },
    changed_after_seeing_numbers: { type: 'array', items: { type: 'string' } },
    not_done: { type: 'array', items: { type: 'string' } },
  },
  required: ['answer_path', 'addendum_path', 'addendum_hash', 'design', 'second_trainings', 'rows', 'between_starts', 'reading', 'description_beyond_the_rule', 'for_the_owner', 'changed_after_seeing_numbers', 'not_done'],
}

phase('Build')
const built = await agent(
  `${CONTEXT}

YOUR TASK: measure what a pre-trained start is worth with one, five and twenty real labelled images WHEN BOTH ARMS ARE TRAINED AT THE SAME RATE, first of all on OCTA-500 (3 mm, large vessels), the test whose validation part is clean for the project's pictures. Work in ${Q}/build/.

1. THE RULES FIRST: ${Q}/build/addendum.md, after the model of the two earlier addenda and fixed before the first training (its SHA-256 into every record). It says what was seen in the two earlier experiments and when; the design; the constants; the reading rule; what is decided by which outcome. The design, which you may cut by a rule that the addendum states but not widen after a number is seen:
   - START CROSSED WITH RATE. For every cell (test, k, draw): training from scratch at 0.002 and at 0.0003; every start at 0.002 and at 0.0003. The first test's steps, images, seeds, windows and threshold rule, unchanged. The first test's own arms (scratch at 0.002, a start at 0.0003) are made again under this addendum, so that every difference that is read is formed between two records of this experiment, and to show that the copy gives the first test's numbers.
   - OCTA-500 whole: k = 1, 5, 20; the three draws; the starts of the first test there (the null set of random curves, the earlier simulator, the project's two sets g1_units_inner and g1lumen_units_inner).
   - TWO TRAININGS OF EVERY START. ${E}/weights holds the saved networks (file names end in s0 and s1): where a start has a second training, run both; where it has one (look: the earlier simulator, the null set), make a second with the harness's own pre-training under another seed and the first test's constants for pre-training, on the same simulated pictures, and say how long it took. The score of each saved network before any label (k = 0) on the validation part belongs in the tables.
   - If the budget allows (about 150 minutes of queue in all; OCTA-500 first and whole): the cells that the second experiment left out and that make its tables whole at equal rates: ROSE-1 superficial and Giarratano at k = 5 (scratch and the four starts at both rates), and training from scratch at 0.0003 at k = 1 on both.
   THE READING RULE, fixed in the addendum: the first test's rule with its floors, applied to a start against scratch AT EACH EQUAL RATE. A start 'helps' (or 'costs') at a k only where both equal-rate readings say so; where they differ the statement is 'it depends on the rate' with both numbers. Beside every reading: the per-draw values, the range when one validation image is left out, and what the two trainings of that start lie apart. The same rule for a start against another start at the same rate (the project's sets against the earlier simulator and against random curves). Decide in the addendum what is said if the best rate differs by k (the second experiment suggests that it does), without choosing a rate by a validation score: the score on the k training images is the only thing a rate may be chosen by, and if you use it, say so beforehand.
2. PLANTED TESTS of your copy of the code before the queue: with the first test's constants your copy gives the first test's record again for three cells; the guards refuse a test part and a validation image in training; a record under another addendum is refused; a saved network of a second training loads and is not the first.
3. THE QUEUE, resumable, taking turns with the other queue; OCTA-500 at k = 1 first, then k = 5, then k = 20, so that the cells that matter most exist early.
4. THE TABLES, by code from the records: per test and k, for every start: start minus scratch with both at 0.002, with both at 0.0003, and the first test's unequal difference beside them; the reading by the rule; the two trainings of a start side by side; the start-by-rate table of means (as the second check's F-sections have it). A second computation with separate code.
5. ${Q}/build/answer.md: the question, the rules, the tables, what they say by the rule AND NOTHING MORE in the section that is called the reading; then, marked as a description, what you would add; what the experiment cannot say (three draws; ten validation images; one small network of 118,305 parameters; designed after two experiments were seen); everything you changed after seeing a number of THIS experiment; and a paragraph for the owner in plain words: with one, five and twenty real labels on OCTA-500, is a network pre-trained on this project's simulated eyes a better start than training from scratch at the same rate, and is it a better start than the earlier simulator or than random curves? Return the summary the schema asks for.`,
  { label: 'equal:build', phase: 'Build', schema: BUILD_SCHEMA },
)

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    findings_path: { type: 'string' },
    stands: { type: 'array', items: { type: 'string' } },
    does_not_stand: { type: 'array', items: { type: 'string' } },
    faults: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['A', 'B', 'C'] }, fault: { type: 'string' }, evidence: { type: 'string' }, remedy: { type: 'string' } }, required: ['severity', 'fault', 'evidence', 'remedy'] } },
    verdict: { type: 'string', enum: ['the reading stands', 'the reading stands with limits', 'the reading does not stand'] },
    for_the_owner: { type: 'string' },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['findings_path', 'stands', 'does_not_stand', 'faults', 'verdict', 'for_the_owner', 'not_checked'],
}

phase('Verify')
const verified = await agent(
  `${CONTEXT}

YOUR TASK: check, independently, the third few-label experiment that a colleague built: ${Q}/build/ (addendum.md, answer.md, log.md, code/, runs/, tables). Their own summary (nobody checked it): ${JSON.stringify(built)}
You did not build it; assume that it has faults and that its summary says more than its numbers bear. Work in ${Q}/verify/ (copy what you run; change nothing of the colleague's or of the earlier experiments').

1. THE RULES WERE FIXED FIRST: the addendum's hash in every record; the time of the addendum against the first training; the colleague's list of what changed after a number was seen against the log and the file times; whether a cut of the design was made by the rule that the addendum states.
2. THE GUARDS: no test part opened, listed or scored (read the code; run the guards against planted paths; watch the files that a run opens); the scored images are exactly the validation parts; no network trained on a real image was kept on disk; a second training of a start was made of simulated pictures alone, with the first test's constants and another seed.
3. THE COPY OF THE CODE against the earlier experiments' code, line by line: within a cell, is the saved network the only thing that differs between a start and scratch at the same rate, and the rate the only thing that differs between the two rates of one arm?
4. THE NUMBERS: every table again from the records by code of your own; five cells trained again in the queue's manner (one training at a time on the machine; take turns with every other queue) and held against their records, among them one cell of each rate at k = 1 and one second training of a start; the reading of every cell by the addendum's rule.
5. TRY TO BREAK THE READING. Is a gain at an equal rate a gain of the start, or of a threshold (chosen on the k images; the marked fraction; both grids), or of one validation image or one draw? Is it larger than what two trainings of that start lie apart? Does the reading change with the rate, and is that said? Is any sentence of the answer's reading or of its paragraph for the owner more than the rule gives (the second experiment's check found three such sentences)? Is a difference between two starts read where the two trainings of one of them lie farther apart?
Write your findings into ${Q}/verify/log.md (a closing entry) and return the summary the schema asks for, with a paragraph in plain words for the owner: what the three experiments together say about pre-training on the project's simulated eyes, and what is still not known.`,
  { label: 'equal:verify', phase: 'Verify', schema: VERIFY_SCHEMA },
)

return { built, verified }
