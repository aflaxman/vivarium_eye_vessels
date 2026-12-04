export const meta = {
  name: 'few-labels-development',
  description: 'Does pre-training on simulated OCTA pictures help when a few real labelled images exist? The few-label test of the protocol, in a development form scored on validation parts only; then an independent check',
  phases: [
    { title: 'Build', detail: 'the development form of the few-label test beside the harness, its addendum to the protocol written before any run, planted tests' },
    { title: 'Runs', detail: 'the queue of trainings, one at a time; tables of paired differences' },
    { title: 'Verify', detail: 'independent: leaks, scores computed again, the reading attacked' },
  ],
}

const N = args.scratch
const EV = N + '/octa/eval'
const FD = EV + '/few_dev'
const TR = N + '/octa/round2/judging/transfer'
const GR = N + '/octa/grader'
const NOTES = args.notes ? '\nNOTES FROM THE COORDINATOR (newer than everything above; where they differ, the notes hold)\n' + args.notes + '\n' : ''
const SETS = JSON.stringify(args.sets || {})

const CONTEXT = `THE PROJECT
A Python package simulates the blood vessels of the healthy human retina and is being extended with capillary beds, depth and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA pictures with exact labels can PRE-TRAIN machine-learning algorithms. The aim for this stage: simulated healthy eyes that are realistic enough for pre-training machine-learning methods.

WHAT EXISTS
- A test harness: ${EV}/ (protocol.md is the authority: read sections 1 to 4, 6, 7, 9.3, 9.4 and 11; code in ${EV}/code with README.md; a virtual environment ${EV}/venv with PyTorch on the CPU). A small U-Net is trained on a simulated set alone (2,000 steps) and scored on real, hand-labelled OCTA: OCTA-500 (large vessels of 3 mm projections; Dice), ROSE-1 superficial (thick and thin vessels; Dice), ROSE-1 deep (centre lines; cl-F1 within 3 px), Giarratano (every visible vessel in regions of 91 x 91 px; Dice). Splits: ${EV}/splits.json. In its development mode (--dev) a set is scored on the real training and validation parts, which its network has never seen. Section 7 of the protocol defines a second test, FEW LABELS: the network is trained further on k real labelled images (k = 1, 2, 5, 10, 20; three draws; steps 500 to 1,000; windows of 64 px; learning rate 3e-4 after pre-training, 2e-3 from scratch; the threshold from the k images) and compared with the same network trained from scratch on the same draws. The harness allows that test only in test mode (code/experiments.py, few_labels(): it scores on the test part), because in development mode the scored images include the training images.
- Trainings on simulated sets alone were run all day (the "transfer" stage: ${TR}/results.md, results.json, log.md; and a second batch with labels by a model of the graders: ${GR}/, if its results exist when you start). Their networks are saved (code/experiments.py, weights_path(tag, test, net, seed)). What they show so far, unverified until their independent checks are in: on OCTA-500 a set whose label follows what the picture shows reaches Dice 0.87 where the best classical filter has 0.81 and a network trained on all real labels 0.91 (validation part); on ROSE-1 superficial every simulated set lies at 0.69 to 0.70 (filter 0.74, all real labels 0.77); on Giarratano at 0.84 to 0.86 (filter 0.86, a plain grey cut 0.875, all real labels 0.88); on ROSE-1 deep at 0.62 to 0.72 (filter 0.37, all real labels 0.59), a row that says mostly that the networks have learned where the graders' ring is.
- Zero-shot scores are a stand-in. What the owner asked for is use for PRE-TRAINING: whether a network that starts from the simulated pictures does better, with few real labels, than one that starts from nothing, from a null set (random curves) or from another group's simulator.
${NOTES}
WHAT THIS EXPERIMENT IS
The few-label test of section 7 in a DEVELOPMENT FORM: the k real labelled images are drawn from the real TRAINING part exactly as section 7 draws them (datasets.few_label_draw), and the network is scored on the real VALIDATION part alone (Giarratano regions 22 to 30; ROSE-1 training-folder images 26 to 30; OCTA-500 eyes 10441 to 10450). The TEST parts are not opened, read, listed or scored by anything in this experiment: Giarratano 31 to 55, the ROSE-1 test folders, OCTA-500 10451 to 10500. They are kept for one final comparison.

The sets to start from, per test, chosen by the coordinator from the zero-shot tables (tags as the harness knows them): ${SETS}. Beside them, for every test: from scratch; the null set (tag nullcurves); the earlier simulator (tag kreitner).

RULES OF EVIDENCE
- The validation parts are small (9 regions, 5 images, 10 eyes). The number to read is the PAIRED difference on the same draw (a pre-trained network minus the from-scratch network trained on the same k images with the same seed; and one pre-trained network minus another), with its mean and its spread over the three draws; no difference under the spread is read as anything. The protocol's own caution holds (end of section 7): a gain of a point or two at equal steps is partly a saving of training time; only gains well above that, or gains that remain at k = 20, speak for better use of labels.
- Everything that could be chosen after seeing a score is fixed in writing BEFORE the first training: the sets, k, draws, steps, learning rates, the window, how the threshold is taken, the score per test, and how a result will be read. That text is ${FD}/addendum.md; the queue refuses to start without it and records its hash in every record.
- No composite score. A table per test.
- ROSE: the pictures and labels under ${N}/octa/restricted are released for academic research only. Numbers measured on them may be reported. No ROSE image, label or per-pixel array is written outside ${N}/octa/restricted/ (use ${N}/octa/restricted/few_dev/ for anything of that kind, and write nothing of the kind if you can avoid it); networks trained further on ROSE images are not kept: delete their weights when their record is written, and say so.
- When you pass on what a colleague found and nobody checked, say that it is unverified.

MACHINE AND QUEUES
- Four cores, 15 GB, shared with many jobs. NEVER two trainings at once on this machine, and nothing else may load PyTorch while a training runs. Other training queues may still be running when you start (the transfer stage's queue ${TR}/code/run_queue.py, the grader stage's queue under ${GR}/): your queue starts a training only when no other process has PyTorch loaded (look at how ${GR}/code/harness_check_full.sh and the transfer queue test that; use a lock file of your own as well), waits otherwise, and runs its trainings at nice 5; every other compute of yours at nice 15, one process at a time. The queue is resumable from its records and writes a log line with the clock at every start and end.
- Do not change a file of ${EV}/code: other queues import it while you work. Put the development form into ${FD}/code/ as modules of its own that import the harness (experiments, train, datasets, metrics) and write records into ${FD}/runs/, never into the harness's runs folders.
- Disk: about 11 GB free for everything. A saved network is small; delete what a record no longer needs.
- Keep a running log (${FD}/log.md): every hypothesis, what you ran, what came out. Read the clock (date -u) for every time you write down; never estimate a time. A cut stage continues from its log and from the records on disk.
- Evidence that arrives after this task was written is put into ${FD}/ as files named NOTE_FROM_THE_COORDINATOR_<time>.md: look for them when you start and about every hour, and say in your log that you read them.
- Put nothing that identifies a person or this project into any web request.`

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    addendum_path: { type: 'string' },
    addendum_hash: { type: 'string' },
    design: { type: 'string', description: 'the development form in plain words: what is drawn, trained, scored, and what differs from section 7' },
    plan: { type: 'array', items: { type: 'object', properties: { test: { type: 'string' }, inits: { type: 'array', items: { type: 'string' } }, ks: { type: 'array', items: { type: 'integer' } }, draws: { type: 'integer' }, trainings: { type: 'integer' } }, required: ['test', 'inits', 'ks', 'draws', 'trainings'] } },
    time_per_training_s: { type: 'string' },
    planted_tests: { type: 'array', items: { type: 'object', properties: { test: { type: 'string' }, result: { type: 'string' }, holds: { type: 'boolean' } }, required: ['test', 'result', 'holds'] } },
    guards_against_leaks: { type: 'array', items: { type: 'string' } },
    queue_command: { type: 'string' },
    not_done: { type: 'array', items: { type: 'string' } },
  },
  required: ['addendum_path', 'addendum_hash', 'design', 'plan', 'time_per_training_s', 'planted_tests', 'guards_against_leaks', 'queue_command', 'not_done'],
}

const RUN_SCHEMA = {
  type: 'object',
  properties: {
    results_path: { type: 'string' },
    done: { type: 'string', description: 'how many trainings of how many, which are missing and why' },
    tables: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          test: { type: 'string' },
          score: { type: 'string' },
          rows: {
            type: 'array',
            items: {
              type: 'object',
              properties: { init: { type: 'string' }, k: { type: 'integer' }, mean: { type: 'number' }, sd_between_draws: { type: 'number' }, minus_scratch_mean: { type: 'number' }, minus_scratch_per_draw: { type: 'array', items: { type: 'number' } } },
              required: ['init', 'k', 'mean', 'sd_between_draws', 'minus_scratch_mean', 'minus_scratch_per_draw'],
            },
          },
          zero_shot_on_validation: { type: 'string', description: 'each pre-trained network before any real label, on the same validation part' },
        },
        required: ['test', 'score', 'rows', 'zero_shot_on_validation'],
      },
    },
    reading: { type: 'array', items: { type: 'string' }, description: 'what the tables carry and what they do not, by the rule of the addendum' },
    surprises: { type: 'array', items: { type: 'string' } },
    sheets: { type: 'array', items: { type: 'string' } },
    weights_deleted: { type: 'string' },
    not_done: { type: 'array', items: { type: 'string' } },
  },
  required: ['results_path', 'done', 'tables', 'reading', 'surprises', 'sheets', 'weights_deleted', 'not_done'],
}

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    leaks: { type: 'array', items: { type: 'object', properties: { check: { type: 'string' }, how: { type: 'string' }, result: { type: 'string' }, clean: { type: 'boolean' } }, required: ['check', 'how', 'result', 'clean'] } },
    recomputed: { type: 'array', items: { type: 'object', properties: { what: { type: 'string' }, theirs: { type: 'string' }, mine: { type: 'string' }, agree: { type: 'boolean' } }, required: ['what', 'theirs', 'mine', 'agree'] } },
    readings: { type: 'array', items: { type: 'object', properties: { claim: { type: 'string' }, verdict: { type: 'string', enum: ['stands', 'stands with a limit', 'does not stand', 'cannot be decided'] }, evidence: { type: 'string' } }, required: ['claim', 'verdict', 'evidence'] } },
    what_the_owner_can_be_told: { type: 'string' },
  },
  required: ['report_path', 'leaks', 'recomputed', 'readings', 'what_the_owner_can_be_told'],
}

phase('Build')
const built = await agent(
  `${CONTEXT}

YOUR TASK: build the development form of the few-label test, fix its rules in writing, and test it, WITHOUT starting the real queue.

1. Read the protocol sections named above and the harness code (experiments.py, train.py, datasets.py, metrics.py, evaluate_simulated.py, report.py, pilot_finetune.py; README.md). Read ${TR}/results.md and, if it exists, the grader stage's results, to see what the sets are and which weights exist (list the weight files that the plan needs and say which are missing; a missing one is trained by its own stage, not by you).
2. Write ${FD}/code/: a function like experiments.few_labels() that draws the same k images from the training part (datasets.few_label_draw), trains with the same steps, window and rates, takes the threshold from the k images, and scores on the VALIDATION part; records under ${FD}/runs/ with every field of the harness's records plus the ids trained on, the ids scored on, and the hash of the addendum. It must refuse, by an assertion that a test exercises, to open a test part, to train on a validation image, or to score an image it trained on. Also the zero-shot score of every pre-trained network on the same validation part (no training), so that every table starts from it.
3. The plan. Tests: octa500_3m, rose1_svc, giarratano, and rose1_dvc if time allows (say what it costs). Inits per test: scratch, nullcurves, kreitner, and the coordinator's sets. k = 1, 5, 20 (20 only where the training part holds 20; Giarratano's training part has 21 regions: all of section 7's draws exist). Three draws. Measure the time of one training of each k on this machine as it is (when no other process has PyTorch loaded: wait for that), and cut the plan to what fits into about three hours of queue, in this order of what goes first: k = 5 and k = 1 for all inits on the three tests, then k = 20, then rose1_dvc. Say what was cut.
4. ${FD}/addendum.md, BEFORE any real training: what is drawn, trained and scored; every number; the score per test; the reading rule (paired differences on the same draw; the spread over draws; what counts as nothing; the protocol's caution about training time); what the test cannot show (small validation parts; one architecture; the labels of each test are their graders' policy). Its SHA-256 goes into the queue and every record.
5. Planted tests, with tiny runs (a few steps) where a run is needed: the guards refuse what they must; two calls with the same draw and seed give the same record; a network 'pre-trained' on the very validation labels (planted, for the test only, on a synthetic picture, never on real validation images) shows a gain that the tables report, and a network pre-trained on noise shows none; the paired-difference table is right on a hand-made set of records.
6. The queue script (resumable; one training at a time; waits while any other process has PyTorch loaded; nice 5; a log line with the clock per start and end) and the table maker (per test: init x k, mean and SD over draws, paired difference to scratch with the three per-draw values, and each pair of pre-trained inits). Do not start the queue: the next stage does.

Return the structured summary.`,
  { label: 'few:build', phase: 'Build', schema: BUILD_SCHEMA },
)

phase('Runs')
const ran = await agent(
  `${CONTEXT}

YOUR TASK: run the queue of the few-label test in its development form and write its tables. A colleague built it: ${FD}/ (code/, addendum.md, log.md). The builder's summary, for orientation: ${JSON.stringify(built)}

1. Read ${FD}/addendum.md and log.md first; do not change the addendum (if you find it wrong, stop and say so instead of running). Check its hash against the builder's.
2. Start the queue with the builder's command as a background process that survives your turn (nohup, a log file), and follow it. It may have to wait for other training queues: say in the log how long it waited. If the machine restarts or the queue dies, start it again: it continues from its records.
3. While it runs: after every block (one test, one k) make the tables and read them by the addendum's rule; write surprises down when you see them, with the hypothesis and the check you would make. Do not add runs that the addendum does not have because a number invites it; put such ideas into your result as proposals.
4. When the queue has ended (or after about three and a half hours of running, with what is there): ${FD}/results.md and results.json: per test the table (init x k: mean, SD over draws, paired difference to scratch per draw and mean; pairs of pre-trained inits), the zero-shot row of each init on the same validation part, and a reading in plain words by the addendum's rule: for which tests and k does starting from a simulated set beat starting from scratch by more than the spread; does it beat the null set and the earlier simulator; does anything remain at k = 20. One chart per test if it helps (dots per draw, a line per init; no ROSE image in any sheet; charts of numbers are fine).
5. Delete the weights of networks trained further on real images when their records are written (ROSE rule for ROSE; do the same for the others to save disk), and say so.

Return the structured summary; every number in it must be in results.json.`,
  { label: 'few:runs', phase: 'Runs', schema: RUN_SCHEMA },
)

phase('Verify')
const verified = await agent(
  `${CONTEXT}

YOUR TASK: check, independently, a few-label test that two colleagues built and ran: ${FD}/ (addendum.md, code/, runs/, results.md, results.json, log.md). Their summaries, for orientation only and not to be trusted: ${JSON.stringify({ built, ran }).slice(0, 40000)}

Write under ${FD}/verify/. Use your own code for everything you compute; do not import their table maker.
1. Leaks, each by a method that would find one: was a test part opened (read the code paths; search the records for any test id; look at file access times only if they can tell you anything on this file system)? Was a validation image among the k trained on, in any record? Is the threshold of each record from its k images and nothing else? Are the draws those of the protocol (datasets.few_label_draw) and the same for every init of a (test, k, draw)? Was the addendum changed after the first record (hashes in the records; file times)? Did a pre-trained network see real labels before (its own stage's records: what it was trained on)? Was any label rule of a simulated set fitted on a validation part (the stages that made the sets say where their rules were fitted: read their logs for it)?
2. Compute again from the records: every mean, spread and paired difference of the tables. Then, for one (test, k, draw, init) per test, train again yourself through the queue's lock (one training at a time; wait while another process has PyTorch loaded) and compare the score with the record (the harness is seeded: say how close it comes).
3. Attack each reading of results.md: is a claimed gain larger than the spread between draws AND than the difference between two trainings of the same thing (the transfer stage measured that for the zero-shot rows: ${TR}/results.md); would it survive leaving out one draw; is it a saving of steps (compare with what from-scratch training gains from more steps in the protocol's section 7 and in the pilot); does the null set show the same gain, in which case the simulated pictures did nothing special; is a difference between two simulated sets real or within the spread.
4. Say in plain words what the owner can be told about the use of the simulated pictures for pre-training, per test, with the limits, and what the final comparison on the test parts would have to hold.

Deliver ${FD}/verify/few_verify.md and return the structured summary.`,
  { label: 'few:verify', phase: 'Verify', schema: VERIFY_SCHEMA },
)

return { built, ran, verified }
