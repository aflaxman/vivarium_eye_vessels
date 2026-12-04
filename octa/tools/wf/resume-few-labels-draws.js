export const meta = {
  name: 'few-labels-draws',
  description: 'E27d: how far two draws of one simulated training set lie apart as starts, before any label and after one, five and twenty real labels; rules fixed first, then an independent check',
  phases: [
    { title: 'Build', detail: 'an addendum fixed before any training; starts from two draws of one set, three trainings each, crossed with rate; tables' },
    { title: 'Verify', detail: 'independent: the rules, the guards, the numbers, whether a difference is the draw' },
  ],
}

const ARGS = {
 "scratch": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad",
 "notes": "1. Written by the coordinator at 11:26 UTC on 4 December; stamp your own log by the clock (date -u).\n2. The third experiment's queue had 108 of 275 records at 11:07 and no failure; the tree experiment's queue and its checker are finished, so the third experiment's queue is the only other trainer until its checker begins. Its jobs take 26 to 65 s; yours will take as long.\n3. The budget of your own queue is about 150 minutes. Do not wait for the other queue to end before you begin: write the addendum and the planted tests now and take turns.\n4. The machine: load about 5 on four processors; builders of package code run tests at nice 15; a builder of capillary networks measures at nice 15. Plan for everything that is not a training to take twice as long.\n5. Nothing about the size of the network belongs to this experiment (the first test's unet, 118,305 parameters), and nothing about other tests than OCTA-500.\n6. If a saved network or a set is not where the task says, say so in your log, look for it under the folders named, and do not make a substitute without saying which."
}

const N = ARGS.scratch
const E = N + '/octa/eval'
const D = E + '/few_dev'
const F = E + '/few_rate'
const C = E + '/few_equal'
const T = N + '/octa/macula/transfer_by_trees'
const Q = E + '/draws'
const NOTES = ARGS.notes ? '\nNOTES FROM THE COORDINATOR (newer than everything above; where they differ, the notes hold)\n' + ARGS.notes + '\n' : ''

const CONTEXT = `THE PROJECT
A Python package simulates the blood vessels of the healthy human retina and is being extended so that simulated OCT angiography (OCTA) pictures with exact labels can PRE-TRAIN machine-learning algorithms. Whether pre-training on such pictures helps is asked by a harness on real labels: ${E}/ (protocol.md; code/README.md; splits.json).

WHAT WAS FOUND THIS MORNING, AND THE QUESTION IT RAISES
An experiment on the trees of the eyes (${T}/; build/answer.md, and its independent check verify/report.md, which is the one to read) compared training sets that differ in the kind of trees. Its check found that ONE SIMULATED TRAINING SET IS ONE DRAW. With the same 24 eyes and the trees exactly as they were, drawing the capillary bed and the noise again (a 'null set') moved the score of a network trained on simulated pictures alone, with no real label, by 0.003 to 0.004 of Dice on the validation part of OCTA-500 and by 0.076 to 0.082 of cl-F1 on ROSE-1 deep: half to all of the differences between the kinds of trees. The scatter between trainings of one set (0.0014 and 0.024 once the seed is taken out) does not show it. So a difference between two simulated sets cannot be read against repeated trainings alone.
The three few-label experiments of this project compare STARTS, each pre-trained on one draw of its set:
1. ${D}/ : the first test (addendum.md, code/, runs/, results.md, verify/few_verify.md).
2. ${F}/ : the second, on the rates of the two arms (build/addendum.md, build/answer.md, build/code/, verify/log.md).
3. ${C}/ : the third, start crossed with rate on OCTA-500, with two trainings of every start (build/addendum.md, build/code/, build/runs/). ITS QUEUE IS STILL RUNNING and its check has not begun: read its addendum and its code, copy its code, and DO NOT read its tables or records for a reading of yours; they are its own and unchecked.
THE QUESTION OF THIS EXPERIMENT: after a network is trained further on one, five and twenty real labelled images, how far do two starts lie apart that were pre-trained on TWO DRAWS OF ONE SET (the same eyes, the same trees, the capillaries and the noise drawn again), beside what two trainings of one draw lie apart, and beside the floors and the differences between kinds of starts that the few-label experiments read? If a new draw moves the score after k labels by as much as the kinds of starts differ, no ranking of simulated sets can be read from one draw each; if the labels wash the draw out, it can.
${E}/FOR_THE_FINAL_COMPARISON.md, items 6 to 10, holds what the earlier experiments ask of any later comparison.

THE MATERIAL (all of it exists; nothing has to be rendered and nothing has to be pre-trained)
- The set U of the tree experiment for OCTA-500 (${T}/build/sets/U/g1lumen_units_inner, named tbt_U_g1lumen_units_inner in its records: 24 eyes 6501 to 6524, 96 pictures, the engine as it is) and its three saved networks, trained on those pictures alone: ${T}/build/weights/tbt__tbt_U_g1lumen_units_inner__octa500_3m__unet__s0.pt, s1, s2 (records in ${T}/build/runs: 2,000 steps at 0.002, batch 4, crop 96, 87 training pictures).
- The null set of the check: the same 24 eyes and trees, the capillary bed and the noise drawn again (${T}/verify/work/null2/sets/U/g1lumen_units_inner), and its three saved networks, trained in the same way: ${T}/verify/work/trainings/null2_octa500_3m_s0.pt, s1, s2 (records beside them; ${T}/verify/log.md says how they were made and what the null re-draws beyond the bed: also the traits that the bed generator adds to an eye, and the noise).
- The earlier set of the same recipe on OTHER eyes (6301 to 6324) and its two saved networks: ${E}/weights/g1lumen_units_inner__octa500_3m__unet__s0.pt and s1. It is a third draw of the recipe, of eyes as well as of capillaries.
- Scores of these eight networks with no real label, validation part of OCTA-500, as their records give them: U 0.8663, 0.8664, 0.8697; null 0.8714, 0.8715, 0.8719; earlier set 0.8737, 0.8764.
${NOTES}
RULES OF EVIDENCE
- The earlier experiments stand as they are. This is a further experiment with rules of its own, fixed in writing before its first training; its records are never pooled with theirs. Say plainly that it was designed after their numbers were seen, and what was seen (the scores with no label above, and the tree experiment's tables).
- No composite score. A difference stands beside the spread between the draws of the k labelled images, beside its range when one validation image is left out, and beside what two trainings of one draw lie apart.
- A reading is worded as the rule that was fixed beforehand gives it. A description that goes further is marked as a description.
- TEST PARTS STAY UNSEEN: OCTA-500 eyes 10451 to 10500, Giarratano regions 31 to 55 and the ROSE-1 test folders are not opened, read, listed or scored by anything here. Use the guards of the first test unchanged (fd_guards.py); the scored images are the validation part of OCTA-500 alone (10441 to 10450), the k labelled images come from its training part by the draws of ${E}/splits.json.
- No network trained on any real image is kept on disk. A network trained on simulated pictures alone may be kept.
- OCTA-500 is a provisional copy (protocol.md says where it came from); about a fifth of its eyes are diseased.
- The person who owns the project is 'the owner' and 'they'; an author of a paper is named, never called he or she. What a colleague found and nobody checked is passed on as unverified.

TOOLS AND RULES
- Python with PyTorch: ${E}/venv/bin/python -I (the only environment with PyTorch).
- ONE TRAINING AT A TIME ON THE WHOLE MACHINE. Your queue starts no training while any other process has PyTorch loaded (fd_machine.other_torch_processes of the third experiment's code shows how to look). The third experiment's queue (${C}/build/code: fd_queue.py, run through fe_turns.py) trains until after 13:00 UTC and HAS PRIORITY; its checker will train a few cells afterwards. Take turns job by job, exactly as the tree experiment's queue did (${T}/build/code/tt_queue.py; read ${T}/NOTE_FROM_THE_COORDINATOR_0814.md and the builder's log for the stall it had and why): your queue is a Python process whose command line holds a file name that ends in queue.py and is NOT fd_queue.py (fe_turns.py takes such a process for another queue and then runs one job per call); it starts no job while a process whose own script is fd_queue.py is alive, and none while another process has PyTorch loaded. A priority queue is recognised by the script name of the process alone, never by a word in a path, so that no shell loop of yours can be taken for one. Train at nice 5 with one thread; the queue is resumable: a record that is there is not made again. Everything else at nice 15.
- The machine has four cores and 15 GB of memory that many jobs share; three processes that ran away were killed by the kernel last night. No process of yours passes 2 GB; anything that could runs as ( ulimit -v 6000000; timeout 600 ... ). The machine was restarted once: write the log entry of each step before the next.
- Write only under ${Q}/ (your own sub-folder: build/ or verify/). Copy the code that you need into your folder and change the copy; say what you changed, line by line. The third experiment's copy (${C}/build/code) takes steps, rate and start from a plan.
- The harness refuses a file named report.md from you: your findings go into your log (a closing entry) and into what you return.
- Keep a running log (log.md in your folder). Read the clock (date -u) in the same step as every time you write down. Notes from the coordinator arrive as ${Q}/NOTE_FROM_THE_COORDINATOR_<time>.md: look when you start and about every half hour, and say in your log that you read them.
- Put nothing that identifies a person or this project into any web request.`

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    answer_path: { type: 'string' },
    addendum_path: { type: 'string' },
    addendum_hash: { type: 'string' },
    design: { type: 'string', description: 'the cells that were run: k, draws of the labelled images, starts, rates, steps; how many trainings, how long; what was cut by which rule' },
    same_recipe: { type: 'string', description: 'whether the eight saved networks were trained with the same constants, and anything in which the two draws differ beside the draw' },
    rows: { type: 'array', items: { type: 'object', properties: { k: { type: 'string' }, rate: { type: 'string' }, null_minus_u: { type: 'string', description: 'mean over trainings and draws of the labelled images, per draw, range without one validation image' }, trainings_of_one_draw: { type: 'string', description: 'what the trainings of U lie apart, and those of the null set' }, earlier_set: { type: 'string', description: 'the earlier set of other eyes beside the two' }, start_minus_scratch: { type: 'string', description: 'each draw against training from scratch at the same rate' }, reads: { type: 'string', description: 'what the rule gives' } }, required: ['k', 'rate', 'null_minus_u', 'trainings_of_one_draw', 'earlier_set', 'start_minus_scratch', 'reads'] } },
    reading: { type: 'string', description: 'what the tables say by the rule fixed beforehand, and nothing more' },
    description_beyond_the_rule: { type: 'string' },
    what_it_means_for_the_few_label_tables: { type: 'string', description: 'by the rule fixed beforehand: can simulated starts be ranked from one draw each at k labels, and how many draws a later experiment needs' },
    for_the_owner: { type: 'string' },
    changed_after_seeing_numbers: { type: 'array', items: { type: 'string' } },
    not_done: { type: 'array', items: { type: 'string' } },
  },
  required: ['answer_path', 'addendum_path', 'addendum_hash', 'design', 'same_recipe', 'rows', 'reading', 'description_beyond_the_rule', 'what_it_means_for_the_few_label_tables', 'for_the_owner', 'changed_after_seeing_numbers', 'not_done'],
}

phase('Build')
const built = await agent(
  `${CONTEXT}

YOUR TASK: measure how far two draws of one simulated training set lie apart as starts, with no label and after one, five and twenty real labelled images of OCTA-500 (3 mm, large vessels). Work in ${Q}/build/.

1. THE RULES FIRST: ${Q}/build/addendum.md, after the model of the earlier addenda and fixed before the first training (its SHA-256 into every record). It says what was seen before and when; the design; the constants; the reading rule; what is decided by which outcome. The design, which you may cut by a rule that the addendum states but not widen after a number is seen:
   - ARMS: the three saved networks of U, the three of the null set, the two of the earlier set, and training from scratch. Every arm at 0.002 and at 0.0003. k = 1, 5, 20 with the first test's steps (500 / 600 / 1,000), images, seeds, windows and threshold rule, and its three draws of the k labelled images. That is 9 arms x 2 rates x 3 k x 3 draws = 162 trainings of 26 to 65 s.
   - ORDER, and what is kept when the budget (about 150 minutes of queue of your own; the other queue's turns do not count) forces a cut: (a) trainings s0 and s1 of U and of the null set, and scratch, at both rates, k = 5, then k = 1, then k = 20; (b) the two networks of the earlier set in the same cells; (c) the third trainings (s2) of U and of the null set.
   - BEFORE ANY TRAINING, and written into the addendum: are the eight saved networks of one recipe (steps, rate, batch, crop, number of pictures, code checksums as their records give them), and what do the two draws differ in beside the capillaries and the noise (the check of the tree experiment names it)? Score each of the eight with no label by your own copy of the code and hold the result against its record.
   THE READING RULE, fixed in the addendum. For every k and rate: (i) the difference between the draws: null minus U, the mean over their trainings and over the three draws of the labelled images, with every single value, and its range when one validation image is left out; (ii) what the trainings of ONE draw lie apart (all pairs within U, all pairs within the null set); (iii) the rule: the draws 'differ' at that k and rate only where the difference between them has one sign in all three draws of the labelled images, is larger than the largest difference between two trainings of one draw, and is above the first test's floor for OCTA-500; else 'no difference that can be read'; and they differ 'after k labels' only where both rates say so. State beforehand what follows for the few-label tables from each outcome (whether simulated starts can be ranked from one draw each at that k) and say that one pair of draws cannot give the scatter between draws, only whether it is there at this size. The earlier set of other eyes is described beside the two by the same numbers and is not part of the rule. Each draw against scratch at the same rate, by the first test's rule, stands in the tables so that the size of a draw can be held against the size of a gain.
2. PLANTED TESTS of your copy of the code before the queue: with the third experiment's constants your copy gives one of ITS records of training from scratch again (one cell; that record is read for this alone); the guards refuse a test part and a validation image in training; a record under another addendum is refused; each of the eight saved networks loads, and no two are the same.
3. THE QUEUE, resumable, taking turns with the other queue as the rules above say; no network trained on a real image stays on disk.
4. THE TABLES, by code from the records, and a second computation with separate code.
5. ${Q}/build/answer.md: the question, the rules, the tables, what they say by the rule AND NOTHING MORE in the section that is called the reading; then, marked as a description, what you would add; what the experiment cannot say (one pair of draws; three draws of the labelled images; ten validation images; one small network; one test; a null set that re-draws more than the capillaries); everything you changed after seeing a number of THIS experiment; and a paragraph for the owner in plain words: when a network that was pre-trained on simulated eyes is trained further on one, five or twenty real labels, does it still matter which draw of the simulated set it saw, and what does that mean for comparing one simulated set with another? Return the summary the schema asks for.`,
  { label: 'draws:build', phase: 'Build', schema: BUILD_SCHEMA },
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

YOUR TASK: check, independently, the experiment on draws that a colleague built: ${Q}/build/ (addendum.md, answer.md, log.md, code/, runs/, tables). Their own summary (nobody checked it): ${JSON.stringify(built)}
You did not build it; assume that it has faults and that its summary says more than its numbers bear. Work in ${Q}/verify/ (copy what you run; change nothing of the colleague's or of the earlier experiments').

1. THE RULES WERE FIXED FIRST: the addendum's hash in every record; the time of the addendum against the first training; the colleague's list of what changed after a number was seen against the log and the file times; whether a cut of the design was made by the rule that the addendum states.
2. THE GUARDS: no test part opened, listed or scored (read the code; run the guards against planted paths; watch the files that a run opens); the scored images are exactly the validation part; no network trained on a real image was kept on disk.
3. THE STARTS ARE WHAT THEY ARE SAID TO BE: the checksums of the eight saved networks against their records; that U and the null set are the same eyes and trees (the tree experiment's check holds the evidence: read it, and test one thing of it yourself); every thing in which the two draws differ beside the capillaries; that the eight were trained with the same constants.
4. THE COPY OF THE CODE against the third experiment's code, line by line: within a cell, is the saved network the only thing that differs between two arms at one rate?
5. THE NUMBERS: every table again from the records by code of your own; four cells trained again in the queue's manner (one training at a time on the machine; take turns with every other queue) and held against their records; the reading of every cell by the addendum's rule.
6. TRY TO BREAK THE READING. Is a difference between the draws the draw, or a threshold (chosen on the k images; both grids), one validation image, one draw of the labelled images, or one training that went wrong? Is 'no difference that can be read' said where the experiment could not have seen one (how large a difference would it have caught)? Does the statement about the few-label tables follow from the rule, and does any sentence for the owner say more than one pair of draws can bear?
Write your findings into ${Q}/verify/log.md (a closing entry) and return the summary the schema asks for, with a paragraph in plain words for the owner.`,
  { label: 'draws:verify', phase: 'Verify', schema: VERIFY_SCHEMA },
)

return { built, verified }
