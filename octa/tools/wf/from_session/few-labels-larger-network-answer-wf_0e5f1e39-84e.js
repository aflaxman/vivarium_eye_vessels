export const meta = {
  name: 'few-labels-larger-network-answer',
  description: 'E35, second part: the queue of 174 trainings has ended; the tables are computed twice (the second time by separate code), the answer is read by the rules that were fixed before the first training, and an independent check tries to break it',
  phases: [
    { title: 'Answer', detail: 'the table maker again, a second computation by separate code, the reading by the fixed rules' },
    { title: 'Verify', detail: 'independent: the rules, the guards, the numbers again, a few cells trained again, whether the reading holds' },
  ],
}

const N = args.scratch
const E = N + '/octa/eval'
const L = E + '/larger'
const B = L + '/build'

const CONTEXT = `THE PROJECT
A Python package simulates the blood vessels of the healthy human retina and is being extended so that simulated OCT angiography (OCTA) pictures with exact labels can PRE-TRAIN machine-learning algorithms. Whether pre-training on such pictures helps is asked by a harness on real labels: ${E}/ (protocol.md; code/README.md; splits.json).

THE EXPERIMENT (E35, 'the few-label test with a wider network')
Four earlier few-label experiments used one small network (118,305 parameters) and found, on OCTA-500 with one to five real labelled images, a gain of pre-training on simulated pictures over training from scratch that by their rule is a saving of training time, and that pictures of random curves give most of. E35 asks two things on OCTA-500 (3 mm, large vessels) with FIVE real labelled images: Q1, is that gain the same for a network of four times the parameters (unet_w32, 471,617) as for the small one; Q2, does a network pre-trained on this project's pictures end where one pre-trained on random curves ends, at each size and at each rate, now that each kind has two draws (U and N; C1 and C2) and every start is pre-trained with the same two seeds. Its rules were fixed in writing BEFORE the first training: ${B}/addendum.md (1,320 lines; SHA-256 57f770944a18e30c2d8f92f94cb9c12a718804e15a4ca3db566fe05d07c2c927; the questions are its section 1.3, what is trained its sections 2 and 3, THE RULES OF READING R1 to R6 its section 4, what is kept its section 5, what it should resolve its section 7, the items of ${E}/FOR_THE_FINAL_COMPARISON.md that it has to meet its section 8, what it cannot say its section 9, the builder's choices its section 10). The design that the addendum follows: ${E}/e35_design/judge/design.md.
WHERE IT STANDS: the gate held (18 of 18 checks) and the queue ran from 19:18 to 23:46 UTC on 4 December 2026: 'queue ended (every job has a record): 172 jobs run in this call in 267.4 min, 0 failed, 0 jobs of the plan without a record' (${B}/logs/queue.log; the builder's log is ${B}/log.md; the records are ${B}/runs/, 190 files; the code is ${B}/code/). No block was cut. The queue's own table maker (${B}/code/lg_tables.py, tested on made-up records only before the queue) wrote ${B}/results.md and ${B}/results.json when the queue ended. NOBODY HAS READ THOSE TABLES OR A VALIDATION SCORE OF A RECORD YET: the coordinator has not, by rule. The addendum (section 10, point 16) leaves 'the second computation by separate code' to this stage.
THE EARLIER EXPERIMENT THAT IS THE MODEL FOR THIS STAGE: E27d in ${E}/draws/ (build/answer.md and verify/log.md): how its answer and its independent check were written. Its table and check scripts compute other rules and are not to be copied.

THE OWNER'S STEER OF 4 DECEMBER (for the paragraph that is written for them): the owner finds that the work has looked too much at 2D labelling tasks and expects simulated OCTA data to be worth most for 3D tasks, where the truth is much harder for people to label. E35 is a 2D test on en face pictures. Say what it shows as what it is, and do not stretch it to 3D.

RULES OF EVIDENCE
- The answer is read by the rules of section 4 of the addendum, word for word, and by nothing else. Every word of a reading is the word that the rule gives. A description that goes further stands in a section of its own and is marked as a description.
- No composite score, and no number across rates or sizes other than those the rules name.
- Say plainly what the experiment was designed after (the addendum's section 1.1) and everything that was changed after a number of THIS experiment was seen. If nothing was, say so.
- TEST PARTS STAY UNSEEN: OCTA-500 eyes 10451 to 10500, the regions 31 to 55 of Giarratano et al. and the ROSE-1 test folders are not opened, read, listed or scored by anything here. The guards of the cell (${B}/code/fd_guards.py) are not changed. The scored images are the validation part of OCTA-500 alone (10441 to 10450). DO NOT OPEN ${E}/runs or the results*.json and results*.md files that stand directly in ${E}/ (they hold test-part scores of an earlier harness); do not run check_protocol.py.
- No network trained on any real image is kept on disk. A network trained on simulated pictures alone may be kept.
- OCTA-500 here is a provisional third-party copy (protocol.md says where it came from); about a fifth of its eyes are diseased. These are validation-part numbers of prototype pictures: no number of this experiment goes into a README of the package or of a data set.
- The person who owns the project is 'the owner' and 'they'; an author of a paper is named, never called he or she. What a colleague found and nobody checked is passed on as unverified.

TOOLS AND RULES
- Python with PyTorch: ${E}/venv/bin/python -I (the only environment with PyTorch). Python without it: /opt/vev/bin/python -I -B.
- ONE TRAINING AT A TIME ON THE WHOLE MACHINE, at nice 5 with one thread, and none while any other process has PyTorch loaded (fd_machine.other_torch_processes of ${B}/code shows how to look). Everything else at nice 15. The machine has four cores and 15 GB of memory that other jobs share; no process of yours passes 2 GB; anything that could runs as ( ulimit -v 6000000; timeout 600 ... ). About 9 GB of disk are free and 8 must stay free.
- Write only under the folder named in your task. Change nothing of ${B}/runs, ${B}/code, ${B}/addendum.md or of the earlier experiments; copy what you want to run.
- The harness refuses a file named report.md from you: your findings go into your log (a closing entry) and into what you return.
- Keep a running log (log.md in your folder). Read the clock (date -u) in the same step as every time you write down.
- Put nothing that identifies a person or this project into any web request; none is needed.`

const ANSWER_SCHEMA = {
  type: 'object',
  properties: {
    answer_path: { type: 'string' },
    records: { type: 'string', description: 'how many records, of which blocks; the addendum hash in every one; anything missing or refused' },
    two_computations: { type: 'string', description: 'the table maker run again and the second computation by separate code: where they agree to the last digit, and every place where they did not, with what the rule says there' },
    q1: { type: 'string', description: 'the reading of Q1 by rules R1 and R2, with the numbers the rules name (per size: mean over draws, half width, the word)' },
    q2: { type: 'string', description: 'the reading of Q2 by rule R4, per size and per rate, with the numbers the rule names' },
    by_products: { type: 'array', items: { type: 'string' }, description: 'R3, R5, R6 and what two initialisations of the from-scratch arm lie apart, each with its numbers and its word' },
    resolution: { type: 'string', description: 'beside every "no difference shown": how large a difference the experiment would have caught' },
    reading: { type: 'string', description: 'what the tables say by the rules fixed beforehand, and nothing more' },
    description_beyond_the_rule: { type: 'string' },
    final_comparison_items: { type: 'string', description: 'how the items of section 8 are met or not met' },
    cannot_say: { type: 'string' },
    for_the_owner: { type: 'string', description: 'a paragraph in plain words: what a larger network changes, whether it matters which simulated pictures a network saw, and that this is a 2D test' },
    changed_after_seeing_numbers: { type: 'array', items: { type: 'string' } },
    not_done: { type: 'array', items: { type: 'string' } },
  },
  required: ['answer_path', 'records', 'two_computations', 'q1', 'q2', 'by_products', 'resolution', 'reading', 'description_beyond_the_rule', 'final_comparison_items', 'cannot_say', 'for_the_owner', 'changed_after_seeing_numbers', 'not_done'],
}

phase('Answer')
const built = await agent(
  `${CONTEXT}

YOUR TASK: compute the tables of E35 twice and read its answer by the rules that were fixed beforehand. Work in ${L}/answer/ (make it; your log is ${L}/answer/log.md).

1. THE RECORDS. Confirm from ${B}/logs/queue.log and with ${B}/lg_progress.py that the queue has ended and that every job of the plan has its record; that every record carries the SHA-256 of the addendum (57f77094...) and of the code files that the addendum names; that no block was cut; that no network trained on a real image is on disk. List what is missing or odd before you read a score.
2. THE TABLE MAKER AGAIN. Run a copy of ${B}/code/lg_tables.py on the records and hold its output against ${B}/results.json and ${B}/results.md (the same SHA-256 of the table maker, the same numbers). It had been tested on made-up records only: read it against section 4 of the addendum rule by rule before you trust a word that it prints, and say where its reading of a rule is a choice (section 10, points 8 to 10 and 13, name the choices that were declared).
3. THE SECOND COMPUTATION, BY SEPARATE CODE. Write code of your own that reads the records directly (not importing lg_tables.py or any module of the build's code but for reading a record's plain JSON) and computes every number that a rule of section 4 reads: S, Scr, P, C, the means, standard deviations and half widths over the draws of the labelled images with the t values of the addendum, G, G2, and whatever R2 to R6 name, with the words THIN and NEAR as section 10 defines them. Hold the two computations against each other number by number and word by word. Where they differ, the words of the rule decide; say which computation was wrong and why, and change neither the records nor the build's code: a corrected table is written in your folder with the difference explained.
4. THE ANSWER: ${L}/answer/answer.md, after the model of E27d's answer. The two questions; what was known before and when the rules were fixed; the design as run; the tables; THE READING, by the rules and nothing more, with the word of each rule and the numbers it names, and beside every 'no difference shown' or 'no gain or cost shown' the resolution (how large a difference this experiment would have caught); the by-products with their rules (R3, R5, R6, the two initialisations of the from-scratch arm); then, marked as a description, what you would add; how each item of section 8 is met or not; what the experiment cannot say (section 9: one test, ten validation eyes, a provisional copy, prototype pictures, five labels, two sizes, nothing on a test part); everything that was changed after a number of this experiment was seen; and a paragraph for the owner in plain words: does a network of four times the size gain more, less or the same from pre-training on simulated pictures as the small one; does it matter whether the pictures were this project's eyes or random curves; and that this is a 2D test which says nothing about 3D tasks.
Return the summary the schema asks for.`,
  { label: 'larger:answer', phase: 'Answer', schema: ANSWER_SCHEMA },
)
if (!built) {
  return { lost: ['larger:answer'], built: null, verified: null }
}

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    findings_path: { type: 'string' },
    stands: { type: 'array', items: { type: 'string' } },
    does_not_stand: { type: 'array', items: { type: 'string' } },
    faults: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['A', 'B', 'C'] }, fault: { type: 'string' }, evidence: { type: 'string' }, remedy: { type: 'string' } }, required: ['severity', 'fault', 'evidence', 'remedy'] } },
    verdict: { type: 'string', enum: ['the reading stands', 'the reading stands with limits', 'the reading does not stand'] },
    the_answer_in_three_sentences: { type: 'string', description: 'for the owner, in plain words, as the check lets it stand: Q1, Q2, and that it is a 2D test' },
    for_the_final_comparison: { type: 'array', items: { type: 'string' }, description: 'what this check asks of any later comparison (to be added to FOR_THE_FINAL_COMPARISON.md by the coordinator)' },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['findings_path', 'stands', 'does_not_stand', 'faults', 'verdict', 'the_answer_in_three_sentences', 'for_the_final_comparison', 'not_checked'],
}

phase('Verify')
const verified = await agent(
  `${CONTEXT}

YOUR TASK: check, independently, the answer of E35 that a colleague has just written: ${L}/answer/ (answer.md, log.md, their second computation), on the records of ${B}/runs. Their own summary (nobody checked it): ${JSON.stringify(built)}
You did not build it; assume that it has faults and that its summary says more than its numbers bear. Work in ${L}/verify/ (make it; copy what you run; change nothing of the colleague's, of the build's or of the earlier experiments').

1. THE RULES WERE FIXED FIRST: the addendum's hash in every record; the time of the addendum (fixed again at 19:07 UTC on 4 December, after an independent reader had found a rule of the gate that no file could meet; the first text is of 18:40) against the first training; what differs between the two texts; the colleague's list of what changed after a number was seen against the logs and the file times; that no block was cut and no job left out.
2. THE GUARDS: no test part opened, listed or scored (read the code; run the guards against planted paths; watch the files that a run opens); the scored images are exactly the ten validation eyes; the draws of the labelled images, the three new ones among them, lie in the training part; no network trained on a real image is kept on disk.
3. THE STARTS ARE WHAT THEY ARE SAID TO BE: the checksums of the pre-trained networks against their records; that the two draws of each kind are draws of one set; that every start of both sizes was pre-trained with the same constants and the same two seeds; the two initialisations of the from-scratch arm; that within a cell the start is the only thing that differs between two arms.
4. THE NUMBERS: every number that a rule of section 4 reads, again from the records by code of YOUR OWN (a third computation: read neither the table maker nor the colleague's code before yours is written); FOUR CELLS TRAINED AGAIN in the queue's manner (two of the small network, two of the wider one; one training at a time on the machine) and held against their records; the word of every rule.
5. TRY TO BREAK THE READING. Is a gain, a cost or a difference the thing it is said to be, or a threshold (chosen on the five trained images; both grids), one validation eye, one draw of the labelled images, one initialisation, or one training that went wrong? Is 'no difference shown' said where the experiment could not have seen one: how large a difference would it have caught, by the spread it measured? Does the reading of Q1 lean on the from-scratch arm being trained out at the rate at which the gain is read (R6), and is it? Does any sentence for the owner say more than five labels, two sizes, one test and ten validation eyes can bear, or stretch a 2D result to 3D?
Write your findings into ${L}/verify/log.md (a closing entry) and return the summary the schema asks for, with the answer in three plain sentences as your check lets it stand.`,
  { label: 'larger:verify', phase: 'Verify', schema: VERIFY_SCHEMA },
)

return { lost: verified ? [] : ['larger:verify'], built, verified }
