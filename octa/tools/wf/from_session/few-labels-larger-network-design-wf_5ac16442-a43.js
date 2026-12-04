export const meta = {
  name: 'few-labels-larger-network-design',
  description: 'E35, design only: the few-label test with a larger network. A scout reads the harness and the four earlier few-label experiments and measures what a larger network costs on this machine; two designers work alone from different angles; a judge attacks both and writes one design with its rules of reading fixed in advance',
  phases: [
    { title: 'Scout', detail: 'facts: the harness, the sets and starts that exist, the spreads measured so far, time and memory per step of larger networks' },
    { title: 'Design', detail: 'two designs side by side, one from the question, one from the statistics' },
    { title: 'Judge', detail: 'attack both, then one design with budget, order of blocks and rules of reading' },
  ],
}

const N = args.scratch
const E = N + '/octa/eval'
const OUT = E + '/e35_design'

const COMMON = `CONTEXT
A research software project simulates the blood vessels of the retina and renders pictures like those of OCT angiography (OCTA) with exact labels. Its owner wants simulated healthy eyes that are realistic enough to pre-train machine-learning methods. A small evaluation harness (${E}/code, protocol ${E}/protocol.md, parts of every real data set in ${E}/splits.json) trains a small U-Net (118,305 parameters) on simulated pictures and scores it on public OCTA data sets with hand-drawn labels.

FOUR FEW-LABEL EXPERIMENTS HAVE BEEN RUN AND CHECKED (their folders hold an addendum fixed before the first training, the code, the records of every training, results and an answer; each was checked by an independent stage):
- ${E}/few_dev (the first test, E27), ${E}/few_rate (E27b: without the slower fine-tuning), ${E}/few_equal (E27c: both arms at the same rate), ${E}/draws (E27d: two draws of one simulated set).
What they found, in short: with 1 or 5 real labelled images a network pre-trained on simulated pictures ends 1.5 to 4 points of Dice above the same network trained from scratch at the same rate (OCTA-500 3 mm, large-vessel label); with 20 little is left; the gain is NOT shown to belong to this project's eyes (an earlier simulator of another group is as good to within about a point, and pictures of random curves give most of the gain); with no real label at all this project's sets stand apart (Dice 0.874 against 0.787). Two draws of this project's set (same eyes and trees, capillaries and noise drawn again) show no difference after labels, to within about 0.4 of a point.
THE BIGGEST LIMIT OF ALL FOUR: one small network. E35 asks whether a larger network changes the picture.

WHAT THE CHECKS OF THOSE EXPERIMENTS ASK OF EVERY LATER ONE: read ${E}/FOR_THE_FINAL_COMPARISON.md in full (items 1 to 17). The ones that bind a design: two or three seeds of the from-scratch arm for every draw of the labelled images; a from-scratch arm that is trained out at every rate used; a null set (a second draw) for EACH KIND of simulated set that is compared; every start pre-trained with more than one seed and all sets with the SAME seeds; differences held against spread like against like; the scores at every threshold kept as numbers; 'no difference shown' with the resolution beside it; on the Giarratano test the labelled and the marked share beside every number and ten draws.

HARD RULES
- TEST PARTS STAY UNSEEN. ${E}/splits.json names training, validation and test parts of every real set (OCTA-500 3 mm: train 10301 to 10440, validation 10441 to 10450, test 10451 to 10500; Giarratano: train 1 to 21, validation 22 to 30, test 31 to 55; ROSE-1: train 01 to 25 and validation 26 to 30 of its training folder, its test folder is the test part). Open no file of a test part, list no test folder, read no record that holds a test-part score (the harness's ${E}/runs and ${E}/results*.{json,md} hold some: do not open them; ${E}/code/check_protocol.py reads test images: do not run it). The earlier experiments carry a guard (fd_guards.py in their code folders): a design uses it.
- ROSE and ROSE-O are held 'for academic research use only': no ROSE image or label, and no array made of one, outside ${N}/octa/restricted; no network trained or fine-tuned on a real image is written to disk at all.
- THE MACHINE: 4 processors and about 15 GB of memory, shared with other work that is running now. Run nothing heavy. A measurement of time per step is a few short runs of one process with one thread (OMP_NUM_THREADS=1, torch.set_num_threads(1)) at nice 5 under ( ulimit -v 6000000; timeout 300 ... ), one at a time; everything else at nice 15. Start no queue of trainings; kill no process that is not your own; delete nothing outside your own folder.
- The evaluation's Python is ${E}/venv/bin/python (it has PyTorch); run it with -I.
- Write only under your own folder (named in your task). Plain words; the person who decides is 'the coordinator', the person the project belongs to is 'the owner'.
- A hard limit, not to be worked past: if a built-in safeguard of the service stops or refuses something, do not try another way round it; say in your result what was refused.`

const SCOUT_SCHEMA = {
  type: 'object',
  properties: {
    facts_path: { type: 'string' },
    harness: { type: 'string', description: 'the network, the training cell, the threshold rule, what a record holds, how a start is given, in a few sentences' },
    sets_and_starts: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, kind: { type: 'string' }, where: { type: 'string' }, pictures: { type: 'string' }, label_rule: { type: 'string' }, saved_networks: { type: 'string' }, second_draw: { type: 'string', description: 'does a second draw exist, and if not, can one be made and what does it cost' } }, required: ['name', 'kind', 'where', 'pictures', 'label_rule', 'saved_networks', 'second_draw'] } },
    spreads_so_far: { type: 'string', description: 'the spreads between trainings, seeds, draws of labelled images and draws of sets that the four experiments measured, per test and number of labels, with where each is written' },
    timings: { type: 'array', items: { type: 'object', properties: { network: { type: 'string' }, parameters: { type: 'number' }, window_px: { type: 'number' }, batch: { type: 'number' }, seconds_per_step: { type: 'number' }, peak_mb: { type: 'number' }, how_measured: { type: 'string' } }, required: ['network', 'parameters', 'window_px', 'batch', 'seconds_per_step', 'peak_mb', 'how_measured'] } },
    larger_network_notes: { type: 'string', description: 'how the harness network can be made larger without another architecture, whether the recipe trains it (loss falls) in a short probe on simulated pictures, anything that breaks' },
    tests_available: { type: 'string', description: 'which real tests have a validation part that a few-label experiment can use, with sizes and the label each has' },
    not_done: { type: 'array', items: { type: 'string' } },
    refused_or_stopped: { type: 'string' },
  },
  required: ['facts_path', 'harness', 'sets_and_starts', 'spreads_so_far', 'timings', 'larger_network_notes', 'tests_available', 'not_done', 'refused_or_stopped'],
}

const DESIGN_SCHEMA = {
  type: 'object',
  properties: {
    design_path: { type: 'string' },
    question: { type: 'string', description: 'the one or two questions the design answers, each as a sentence that a result can contradict' },
    network: { type: 'string' },
    tests: { type: 'string' },
    arms: { type: 'string', description: 'starts, seeds, draws of sets, numbers of labels, draws of labelled images, rates, steps' },
    trainings: { type: 'number' },
    budget_minutes: { type: 'number' },
    budget_basis: { type: 'string' },
    resolution: { type: 'string', description: 'what size of difference the design can tell from none, per comparison, and from which measured spread that follows' },
    rules_of_reading: { type: 'string' },
    what_it_cannot_say: { type: 'array', items: { type: 'string' } },
    order_and_cut: { type: 'string', description: 'order of blocks and the rule of what is cut when time runs out, fixed in advance' },
    open_decisions: { type: 'array', items: { type: 'string' } },
  },
  required: ['design_path', 'question', 'network', 'tests', 'arms', 'trainings', 'budget_minutes', 'budget_basis', 'resolution', 'rules_of_reading', 'what_it_cannot_say', 'order_and_cut', 'open_decisions'],
}

const JUDGE_SCHEMA = {
  type: 'object',
  properties: {
    synthesis_path: { type: 'string' },
    verdict: { type: 'string', enum: ['run the design I wrote', 'run it only after the named things are settled', 'do not run a larger-network experiment now'] },
    reasons: { type: 'string' },
    design_in_short: { type: 'string' },
    taken_from_a: { type: 'array', items: { type: 'string' } },
    taken_from_b: { type: 'array', items: { type: 'string' } },
    faults_of_a: { type: 'array', items: { type: 'string' } },
    faults_of_b: { type: 'array', items: { type: 'string' } },
    trainings: { type: 'number' },
    budget_minutes: { type: 'number' },
    what_each_outcome_would_mean: { type: 'string', description: 'for each possible result, what it changes for the project: the claims of a data set README, the final comparison, the next experiment' },
    risks: { type: 'array', items: { type: 'string' } },
    decisions_for_the_coordinator: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['synthesis_path', 'verdict', 'reasons', 'design_in_short', 'taken_from_a', 'taken_from_b', 'faults_of_a', 'faults_of_b', 'trainings', 'budget_minutes', 'what_each_outcome_would_mean', 'risks', 'decisions_for_the_coordinator', 'not_checked'],
}

phase('Scout')
const scout = await agent(`${COMMON}

YOUR TASK: THE FACTS THAT A DESIGN OF E35 NEEDS. Your folder: ${OUT}/scout (make it). Write ${OUT}/scout/facts.md and return the summary asked for. You design nothing.
1. THE HARNESS. Read ${E}/code/models.py, train.py, simset.py, datasets.py, metrics.py and the training cell of the latest experiment (${E}/draws/build/code). Say: what the network is and which numbers make it larger without another architecture (width, depth), what one fine-tuning cell does (images, windows, steps, rate, seed, threshold rule, grids), what a record holds, how a start is handed in, what the guard refuses.
2. THE SETS AND THE STARTS THAT EXIST. List every simulated training set that the four experiments used or that lies ready (this project's sets of several kinds, the earlier simulator of another group under ${E}/simsets/kreitner2024*, random curves under ${E}/simsets/null_curves, the unchanged set U and its null set of the tree experiment, the earlier set on other eyes): where it lies, how many pictures, the label rule, which saved pre-trained networks exist for it (${E}/weights and the experiments' own folders) with their seeds, and whether a SECOND DRAW of that kind exists. Where none exists, say whether one can be made with what is on the machine (${E}/code/make_null_set.py, prepare_kreitner.py, simset.py, the generator of random curves) and what it would cost in time. Do not make one.
3. THE SPREADS MEASURED SO FAR. From the answers, results and check findings of the four experiments (not from ${E}/runs): for each test and number of labels, how far apart lie (a) repeated trainings of one start, (b) two seeds of one pre-training, (c) draws of the labelled images, (d) two draws of one set; the from-scratch arm's spread; what each arm loses to the threshold rule. Give the numbers with the file each stands in.
4. WHAT A LARGER NETWORK COSTS HERE. Measure, one process with one thread at nice 5, seconds per training step and peak memory for the harness's network as it is and for three larger ones of the same architecture (about 4, 10 and 25 times the parameters; say exactly how each is made), at batch 4 with windows of 64 px (fine-tuning) and 96 px (pre-training), on simulated pictures only (a few dozen steps after a warm-up are enough; give the spread over the steps). Then one short probe per larger network with the pre-training recipe as the experiments used it (2,000 steps at 0.002 was the recipe; run at most 300 steps, or 4 minutes, whichever comes first): does the loss fall as it does for the small network, is anything unstable? Also measure the same with two threads for the 10-times network, so that a design can weigh a second thread. Say what the machine was doing while you measured (load average before and after).
5. THE TESTS. Which real tests have a validation part that a few-label experiment can use (from ${E}/splits.json and ${E}/protocol.md; open no test part): size of training and validation parts, what the label is, what the four experiments used and why some tests were left out.
About twenty-five minutes.`, { label: 'e35:scout', phase: 'Scout', schema: SCOUT_SCHEMA })

if (!scout) {
  log('NO RESULT from e35:scout; no design was made')
  return { lost: ['e35:scout'], scout: null, designs: [], judge: null }
}
log(`scout: ${scout.timings.length} timings, ${scout.sets_and_starts.length} sets`)

const FACTS = `THE SCOUT'S FACTS (a colleague measured and read; the full text is ${scout.facts_path}; check anything a decision rests on)
- Harness: ${scout.harness}
- Sets and starts: ${JSON.stringify(scout.sets_and_starts)}
- Spreads so far: ${scout.spreads_so_far}
- Timings: ${JSON.stringify(scout.timings)}
- Larger network: ${scout.larger_network_notes}
- Tests: ${scout.tests_available}
- Not done by the scout: ${JSON.stringify(scout.not_done)}`

const DESIGNERS = [
  {
    key: 'a',
    angle: `YOUR ANGLE: THE QUESTION FIRST. Start from what the owner and the project need to know and can act on: (i) is pre-training on simulated pictures worth MORE or LESS with a larger network (does the small network hide or inflate the gain); (ii) with a larger network, does it matter WHICH simulated pictures (this project's eyes against the earlier simulator against random curves), now that every kind can have its null draw; (iii) anything else that a result could change (what a data set's README may claim; what the final comparison on the test parts should use). Choose the fewest arms that answer the most important of these with rules a result can contradict, and say plainly which questions you leave out and why.`,
  },
  {
    key: 'b',
    angle: `YOUR ANGLE: THE STATISTICS FIRST. Start from the size of difference that would matter (say what and why, in points of Dice) and from the spreads that were measured: how many seeds of the from-scratch arm, seeds of each pre-training, draws of each kind of set and draws of the labelled images does it take to tell that difference from none, like against like, on each candidate test? Which test gives the most information per hour (OCTA-500 large vessels has small spreads and a label unlike capillaries; the Giarratano regions and ROSE-1 have capillary-level labels and larger spreads)? Then fit the design into the hours, and say what the design resolves in every comparison it makes.`,
  },
]

phase('Design')
const designs = (await parallel(DESIGNERS.map(d => () =>
  agent(`${COMMON}

${FACTS}

YOUR TASK: A DESIGN OF E35, the few-label test with a larger network. You work alone; another designer works from another angle and a judge will attack both. Your folder: ${OUT}/design_${d.key} (make it). Write ${OUT}/design_${d.key}/design.md and return the summary asked for.
${d.angle}
WHAT A DESIGN HOLDS: the question or questions, each as a sentence that a result can contradict; the network (which of the scout's larger ones, and why not larger or smaller); the test or tests, validation parts only; the starts (kinds of sets, draws, seeds of the pre-training; which saved networks cannot be used because they are the small network's) and the pre-trainings that have to be made first; the numbers of labels, the draws of the labelled images, the rate or rates and steps, with how you make sure that the from-scratch arm is trained out; the count of trainings and the minutes they take by the scout's timings, with the machine shared; the order of blocks and the rule of what is cut when the time runs out, fixed in advance; THE RULES OF READING written so that they can be fixed before the first training (which numbers are compared, against which spread, which words follow); what is kept (scores at every threshold, losses); what the design cannot say. Give TWO sizes: what you would run in at most 6 hours of one training process, and what you would add with 12 hours; say whether a second thread for the training is worth what it takes from the other work on the machine.
Bind yourself to FOR_THE_FINAL_COMPARISON.md items 10, 12, 13, 15 and 16, or say exactly which you cannot meet in the hours and what the reading loses by it. You may read the four experiments' addenda as models of rules fixed in advance. You run no training. About twenty minutes.`, { label: 'e35:design-' + d.key, phase: 'Design', schema: DESIGN_SCHEMA })
    .then(r => (r ? { designer: d.key, ...r } : null))
))).filter(Boolean)

if (!designs.length) {
  log('NO RESULT from either designer; nothing was judged')
  return { lost: ['e35:design-a', 'e35:design-b'], scout, designs: [], judge: null }
}
const lostDesigns = DESIGNERS.map(d => d.key).filter(k => !designs.some(x => x.designer === k)).map(k => 'e35:design-' + k)
if (lostDesigns.length) log('NO RESULT from: ' + lostDesigns.join(', ') + '; the judge has one design only')

phase('Judge')
const judge = await agent(`${COMMON}

${FACTS}

THE DESIGNS (each written alone; full texts at the paths given)
${designs.map(x => `DESIGN ${x.designer.toUpperCase()} (${x.design_path}): question: ${x.question} | network: ${x.network} | tests: ${x.tests} | arms: ${x.arms} | trainings: ${x.trainings}, minutes: ${x.budget_minutes} (${x.budget_basis}) | resolution: ${x.resolution} | rules of reading: ${x.rules_of_reading} | cannot say: ${JSON.stringify(x.what_it_cannot_say)} | order and cut: ${x.order_and_cut} | open: ${JSON.stringify(x.open_decisions)}`).join('\n\n')}

YOUR TASK: JUDGE AND WRITE ONE DESIGN. Your folder: ${OUT}/judge (make it). Read both design files in full and the scout's facts, and check against the sources whatever a decision rests on (a timing, a spread, whether a set or a saved network exists as said).
1. ATTACK each design: can a test part leak; does anything rest on a number of the validation part that was already used to choose something; is a comparison circular (two arms read against the same from-scratch runs counted as two findings); is the from-scratch arm trained out; are like and like compared; can the stated resolution be reached with the stated seeds and draws (recompute it from the measured spreads); is the budget real on a shared machine (the earlier queues took 1.7 times their job minutes in clock time); what happens if the larger network does not train with the recipe; which FOR_THE_FINAL_COMPARISON items are missed.
2. Say first whether a larger-network experiment should be run NOW at all with the simulated sets that exist (they were rendered by prototypes; the project's own data set command with the instrument model is weeks of work away, and the final comparison on the test parts will be made once, with that): what would each outcome change? If nothing a result could change, say 'do not run it now'.
3. WRITE THE DESIGN to run: ${OUT}/judge/design.md, complete enough that a builder can write the addendum from it without choosing anything: network, tests, starts and the pre-trainings to make, seeds, numbers of labels, draws, rate and steps, the count and the minutes by block, the order, the rule of the cut, the rules of reading with their words, what is kept, what it cannot say. One size for at most 6 hours of training-process time, and what 12 hours would add. Say what you took from each design and what you threw out.
4. List the decisions that are the coordinator's to make before a builder starts.
You run no training. About twenty minutes.`, { label: 'e35:judge', phase: 'Judge', schema: JUDGE_SCHEMA })

if (!judge) log('NO RESULT from e35:judge; two designs stand unjudged')
return { lost: [...lostDesigns, ...(judge ? [] : ['e35:judge'])], scout, designs, judge }
