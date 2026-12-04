export const meta = {
  name: 'few-labels-larger-network-prepare',
  description: 'E35, first part: the few-label test with a network of four times the parameters, by the judged design. A builder fixes the rules in writing and prepares code and planted tests; an independent reader checks them before any training; a launcher mends what was found, runs the gate and starts the detached training queue',
  phases: [
    { title: 'Prepare', detail: 'addendum from the judged design, the cell\'s copy with its declared changes, planted tests; no training on a real image' },
    { title: 'Preflight', detail: 'independent: the addendum against the design and the standing requirements, the guard, the plan and its minutes; go or mend' },
    { title: 'Launch', detail: 'mends applied before the first training, the gate, then the queue started detached' },
  ],
}

const N = args.scratch
const E = N + '/octa/eval'
const Q = E + '/larger'
const DESIGN = E + '/e35_design/judge/design.md'
const FACTS = E + '/e35_design/scout/facts.md'

const CONTEXT = `THE PROJECT
A Python package simulates the blood vessels of the healthy human retina and is being extended so that simulated OCT angiography (OCTA) pictures with exact labels can PRE-TRAIN machine-learning algorithms. Whether pre-training on such pictures helps is asked by a harness on real labels: ${E}/ (protocol.md; code/README.md; splits.json). Four few-label experiments have been run and independently checked: ${E}/few_dev (E27), ${E}/few_rate (E27b), ${E}/few_equal (E27c), ${E}/draws (E27d). Each fixed its rules in an addendum before its first training, wrote the addendum's SHA-256 into every record, and ran its trainings in a detached, resumable queue, one training at a time. Their biggest limit is one small network (118,305 parameters).

THIS EXPERIMENT (E35) asks whether a larger network changes the picture. ITS DESIGN IS FIXED: ${DESIGN} (written by a judge who attacked two designs; sections 4.1 to 4.14 are the design, in its SIX-HOUR size). The facts it rests on: ${FACTS}. What every later comparison owes the earlier checks: ${E}/FOR_THE_FINAL_COMPARISON.md (items 1 to 17).

THE COORDINATOR'S DECISIONS ON THE DESIGN'S OPEN POINTS (decision D24; they hold where the design leaves a choice):
1. It is run now, in the six-hour size: 360 minutes of jobs. The twelve-hour part of section 5 is NOT part of this experiment and not of its addendum; what would follow is decided as a new experiment when this one is read.
2. The size is four times the parameters (widths 32, 64, 128; 471,617 parameters), with both questions, as section 4 has it.
3. Draws 3, 4 and 5 of the labelled images may be used: they are new draws by the harness's own rule, all in the training part; one check of the cell's copy changes and the guard file fd_guards.py stays byte for byte.
4. The numbers that the judge set stand: 'trained out' as under 0.005 from twice the steps; the gate's limits (0.45 for the end loss of a wide from-scratch cell, 0.31 for the end loss of the first wide pre-training); the seeds 7000 + draw and 20261204; 95 % intervals with the draw as the unit; the floor of 0.010 of the earlier addenda.
5. Left out, as the design says: the earlier simulator of another group, the earlier set of other eyes at the wider size, one and twenty labels, the Giarratano and ROSE-1 tests.
6. No number of this experiment is quoted in a README of the package or of a data set: these are validation-part numbers of prototype sets. They go into the answer and the owner's log, each with 'validation part', the rate and the network size beside it.

RULES OF EVIDENCE (as in the earlier experiments)
- The earlier experiments stand as they are; this one has rules of its own, fixed before its first training, and its records are never pooled with theirs. It was designed after their numbers were seen: the addendum says what was seen.
- A reading is worded as the rule fixed beforehand gives it; a description that goes further is marked as one. Where the rule gives nothing the words are 'no difference shown', with what the experiment resolves beside it (FOR_THE_FINAL_COMPARISON items 13 and 15). A difference is held against spread like against like (item 16).
- TEST PARTS STAY UNSEEN: OCTA-500 eyes 10451 to 10500, Giarratano regions 31 to 55 and the ROSE-1 test folders are not opened, read, listed or scored by anything here. ${E}/runs, ${E}/results*.json and ${E}/results*.md hold test-part scores: do not open them; the reference record of the small curve starts is the development record that the design names (eval/runs_dev), never the record of that tag in eval/runs; ${E}/code/check_protocol.py reads test images: do not run it. The guard fd_guards.py is used unchanged.
- No network trained on any real image is kept on disk. A network trained on simulated pictures alone may be kept (the pre-trainings are).
- OCTA-500 is a provisional copy; about a fifth of its eyes are diseased.

TOOLS AND RULES OF THE MACHINE
- Python with PyTorch: ${E}/venv/bin/python -I (the only environment with PyTorch).
- ONE TRAINING AT A TIME ON THE WHOLE MACHINE: the queue starts no job while any other process has PyTorch loaded (fd_machine.other_torch_processes of the earlier code shows how to look). No other training queue is running now. Train at nice 5 with one thread; the queue is a detached Python process (it must survive the end of the agent that starts it and a restart of the session's worker: setsid and nohup, its own log file), resumable (a record that is there is not made again), with a time limit per job that fits the job (a pre-training of the wider network takes about 10 minutes of one thread on this shared machine, a cell 1.5 to 3). It leaves the weight of its scheduling group alone (item 16). Everything else of yours runs at nice 15.
- Four processors and about 15 GB of memory are shared with other work that runs now (builds and tests at nice 15). No process of yours passes 2 GB; anything that could runs as ( ulimit -v 6000000; timeout 600 ... ). The worker of the session can be restarted at any time: write the log entry of each step before the next.
- Write only under ${Q}/ (make it; sub-folders build/ and preflight/). Copy the code that you need into your folder and change the copy; say what you changed, line by line. The copy to start from is E27d's (${E}/draws/build/code), whose queue, plan, guard, records, tables and planted tests are the model.
- Keep a running log (log.md in your sub-folder). Read the clock (date -u) in the same step as every time you write down. Notes from the coordinator arrive as ${Q}/NOTE_FROM_THE_COORDINATOR_<time>.md: look when you start and before you start a queue.
- IF YOUR FOLDER ALREADY HOLDS WORK when you begin (an addendum, code, records), you are not the first at this stage: the one before you was cut and did nothing wrong. Read what is there, take it as your own work in progress and go on from it. Look with ps for a queue that is running before you start one; NEVER start a second queue; never change an addendum after a training on a real image has run under it.
- A hard limit, not to be worked past: if a built-in safeguard of the service stops or refuses something, do not try another way round it; say in your result what was refused.
- The person who owns the project is 'the owner' and 'they'; who decides is 'the coordinator'. Put nothing that identifies a person or this project into any web request (none should be needed).`

const PREPARE_SCHEMA = {
  type: 'object',
  properties: {
    addendum_path: { type: 'string' },
    addendum_sha256: { type: 'string' },
    code_dir: { type: 'string' },
    declared_changes: { type: 'array', items: { type: 'string' }, description: 'every change of the cell\'s copy against E27d\'s code, line by line or function by function' },
    plan: { type: 'string', description: 'the blocks in order with their counts of trainings and planned minutes, the rule of the cut, the gate' },
    trainings_planned: { type: 'number' },
    minutes_planned: { type: 'number' },
    planted_tests: { type: 'string', description: 'what was planted and what each test gave' },
    departures_from_the_design: { type: 'array', items: { type: 'string' } },
    open_points: { type: 'array', items: { type: 'string' } },
    trained_on_a_real_image: { type: 'boolean', description: 'true if anything was trained on a real image in this stage (it should be false)' },
    refused_or_stopped: { type: 'string' },
  },
  required: ['addendum_path', 'addendum_sha256', 'code_dir', 'declared_changes', 'plan', 'trainings_planned', 'minutes_planned', 'planted_tests', 'departures_from_the_design', 'open_points', 'trained_on_a_real_image', 'refused_or_stopped'],
}

const PREFLIGHT_SCHEMA = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['go', 'go after the mends listed', 'no go'] },
    findings_path: { type: 'string' },
    must_mend: { type: 'array', items: { type: 'object', properties: { where: { type: 'string' }, what: { type: 'string' }, mend: { type: 'string' } }, required: ['where', 'what', 'mend'] } },
    checked: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['verdict', 'findings_path', 'must_mend', 'checked', 'not_checked'],
}

const LAUNCH_SCHEMA = {
  type: 'object',
  properties: {
    started: { type: 'boolean' },
    why_not: { type: 'string' },
    addendum_sha256: { type: 'string', description: 'of the addendum as it stands at the first training' },
    mends_applied: { type: 'array', items: { type: 'string' } },
    mends_not_applied: { type: 'array', items: { type: 'string' } },
    gate: { type: 'string', description: 'what each part of the gate gave, with the numbers' },
    queue_pid: { type: 'number' },
    queue_started_utc: { type: 'string' },
    queue_log: { type: 'string' },
    how_to_see_progress: { type: 'string', description: 'one command that prints how many jobs are done, which block runs, minutes spent and planned, and whether the queue is alive' },
    how_to_resume_if_it_died: { type: 'string', description: 'the exact command that starts the queue again where it stopped' },
    expected_end_utc: { type: 'string' },
    refused_or_stopped: { type: 'string' },
  },
  required: ['started', 'why_not', 'addendum_sha256', 'mends_applied', 'mends_not_applied', 'gate', 'queue_pid', 'queue_started_utc', 'queue_log', 'how_to_see_progress', 'how_to_resume_if_it_died', 'expected_end_utc', 'refused_or_stopped'],
}

phase('Prepare')
const prepared = await agent(`${CONTEXT}

YOUR TASK: PREPARE E35 UP TO, AND NOT INCLUDING, ITS FIRST TRAINING ON A REAL IMAGE. Work in ${Q}/build/.
1. THE RULES FIRST: ${Q}/build/addendum.md, after the model of E27d's addendum (${E}/draws/build/addendum.md), written from sections 4.1 to 4.14 of the design and the coordinator's decisions, complete enough that the code can be held against it: what was seen before and when; the questions; the network of each size; the test and the guard; the sets, the starts (with file and SHA-256 for every saved network that is used) and the pre-trainings to make; training from scratch and its two initialisations; labels, draws (the identifiers of the images of draws 3 to 5 written out), rates and steps; the blocks, their order, the planned minutes, the gate and the rule of the cut; THE RULES OF READING with their words, exactly as section 4.9 has them; what is kept (4.10: the counts at every threshold, the loss of every step); what it cannot say; the plan block that the queue reads. Where the design leaves something that a builder has to choose, choose, and list the choice as an open point for the reader who checks you. Do not widen the design.
2. THE CODE: a copy of E27d's (${E}/draws/build/code) in ${Q}/build/code with the declared changes of section 4.11 and no others: the wider network under a name of its own, the second initialisation handed in as a file, draws 3 to 5 (one check of the cell's copy; fd_guards.py byte for byte), the counts at every threshold on the fine grid per validation eye and per trained image, the pre-training route with save_record replaced so that nothing is written into or read from ${E}/runs, the table maker writing its own SHA-256 into its output, the queue with a time limit that fits each kind of job. Make the second set of random curves as the design says (make_null_set.make with seed 20261204, 300 pictures; simulated material, into ${Q}/build/sets).
3. PLANTED TESTS, all without training on a real image where the design allows it, and each written down with its result: the guard refuses a test part, a validation image in training and a moved split; a record under another addendum is refused; every saved network that is used loads and has the SHA-256 of the addendum; the fine threshold grid gives the harness's own two readings again on a made-up output; the plan has the counts and minutes that the addendum states; the queue's cut rule cuts whole blocks from the end on made-up minutes. The checks of the design that need a training (the planted cell that must be E27d's record again; the small network pre-trained on U with seed 0 that must be the saved file bit for bit; the two wide from-scratch cells of the gate) are NOT run by you: they are the gate, and a colleague runs them after an independent reader has seen your addendum. Leave a script that runs the gate and one that starts the queue detached, and say how each is called.
4. Return the summary asked for. You start no queue and train nothing on a real image. About forty minutes.`, { label: 'larger:prepare', phase: 'Prepare', schema: PREPARE_SCHEMA })

if (!prepared) {
  log('NO RESULT from larger:prepare; nothing was checked and nothing started')
  return { lost: ['larger:prepare'], prepared: null, preflight: null, launched: null }
}
log(`prepare: addendum ${prepared.addendum_sha256.slice(0, 8)}, ${prepared.trainings_planned} trainings, ${prepared.minutes_planned} minutes planned`)

phase('Preflight')
const preflight = await agent(`${CONTEXT}

YOUR TASK: READ, BEFORE ANY TRAINING, WHAT A COLLEAGUE PREPARED, and say go, mend or no go. You did not write it; six hours of the machine and the fifth look at the same ten validation eyes hang on it. Work in ${Q}/preflight/ (copy what you run; change nothing of the colleague's). The colleague's summary (nobody checked it): ${JSON.stringify(prepared).slice(0, 14000)}
1. THE ADDENDUM AGAINST THE DESIGN (${DESIGN}, sections 4.1 to 4.14) and the coordinator's six decisions: is every arm, seed, draw, rate, step count, block and rule of reading there as the design has it; is anything widened or left open that a result could later bend; are the words of every reading fixed; does it say what was seen before? Against ${E}/FOR_THE_FINAL_COMPARISON.md items 10, 12, 13, 15, 16: which are met, which in their least form, which not, and does the addendum say so itself?
2. THE GUARD AND THE TEST PARTS: fd_guards.py byte for byte the first test's; draws 3 to 5 lie in the training part and share no eye with the validation part (compute it from splits.json and the harness's rule); nothing in the code opens ${E}/runs, a results file or a test folder (read the code; run the planted tests yourself; trace the files that the import of the code and one made-up cell open); no network trained on a real image can be written.
3. THE CODE AGAINST E27d's (a diff, line by line): are the declared changes all the changes; within a cell, is the start the only thing that differs between two arms at one rate and size; does the second initialisation keep the windows of the draw; does the wider network have the parameters stated.
4. THE PLAN: counts and minutes recomputed from the scout's times (${FACTS}) with the machine shared; the order; the rule of the cut; time limits per job; that the queue is one process at a time, detached, resumable, and leaves its scheduling group alone.
5. THE RULES OF READING: can each fail (a rule that no outcome can contradict is no rule); is like held against like; recompute one stated resolution from E27d's records (validation part only).
Return 'go', 'go after the mends listed' (each mend exact enough that a colleague applies it without choosing), or 'no go'. Write your findings to ${Q}/preflight/findings.md. You train nothing. About twenty-five minutes.`, { label: 'larger:preflight', phase: 'Preflight', schema: PREFLIGHT_SCHEMA })

if (!preflight) {
  log('NO RESULT from larger:preflight; nothing is started without it')
  return { lost: ['larger:preflight'], prepared, preflight: null, launched: null }
}
if (preflight.verdict === 'no go') {
  log('The preflight says no go; nothing is started')
  return { lost: [], prepared, preflight, launched: null }
}

phase('Launch')
const launched = await agent(`${CONTEXT}

YOUR TASK: MEND, RUN THE GATE, START THE QUEUE. A colleague prepared E35 in ${Q}/build/ (summary, unchecked by you: ${JSON.stringify(prepared).slice(0, 9000)}). An independent reader checked it before any training: verdict '${preflight.verdict}'; its findings: ${preflight.findings_path}; what must be mended: ${JSON.stringify(preflight.must_mend)}; what it did not check: ${JSON.stringify(preflight.not_checked)}.
1. Apply every mend exactly; where a mend needs a choice, take the more cautious reading and say so. The addendum may change NOW, because no training on a real image has run under it; after your changes compute its SHA-256, make the file read-only, and run the planted tests again (all must hold). A mend that you cannot apply without changing the design: do not start; return why.
2. Look with ps that no queue and no other process with PyTorch is running. Then THE GATE, as the addendum has it (the planted cell that must be E27d's record again; the small network pre-trained on U with seed 0 that must be the saved file bit for bit; the two wide from-scratch cells with their stop rules on training losses), one job at a time at nice 5 with one thread. If the gate fails, start nothing more and return what it gave: that is then the result of the experiment so far.
3. START THE QUEUE detached (setsid, nohup, its own log; it must go on when you end), look after two minutes that its first job runs, and return: its process id, its log, ONE command that prints its progress (jobs done, the block that runs, minutes spent and planned, alive or not), the exact command that starts it again where it stopped if the machine restarts, and when you expect it to end. You do not wait for the queue: the coordinator watches it, and the tables, the answer and the independent check are a later stage.
About thirty minutes.`, { label: 'larger:launch', phase: 'Launch', schema: LAUNCH_SCHEMA })

if (!launched) log('NO RESULT from larger:launch; look with ps whether a queue runs before anything else is started')
return { lost: launched ? [] : ['larger:launch'], prepared, preflight, launched }
