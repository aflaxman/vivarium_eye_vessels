export const meta = {
  name: 'octa-eval-harness',
  description: 'Build the harness that tests whether simulated OCTA is useful for pre-training, run the baselines that need no simulator of ours, then check it independently',
  phases: [
    { title: 'Build', detail: 'environment, data loaders, small networks, metrics, baselines on real and on published synthetic data' },
    { title: 'Check', detail: 'leakage, metrics, one run reproduced, numbers against published ones' },
  ],
}

const N = args.scratch
const E = N + '/octa/eval'
const R = N + '/octa/research'

const CONTEXT = `THE PROJECT
A Python package simulates the blood vessels of the healthy human retina. It is being extended with capillary beds, depth and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images with exact labels can pre-train machine-learning algorithms. The simulator of OCTA images does not exist yet. Your work is the test it will have to pass: does training on simulated images help on real, hand-labelled OCTA?

WHAT HAS BEEN ESTABLISHED
Read ${R}/prior_work_verified.md first (and ${R}/prior_work.md, which it corrects): what earlier simulators achieved on which real data sets with which label policies, the published reference numbers and why several of them cannot be trusted as floors, the human ceiling on capillary labels, and three proposed experiments. Its conclusions that matter here: every baseline must be run locally in the same code; small networks at full resolution suffice (about 0.1 million parameters, no down-sampling); report clDice, a centre-line score with tolerance and the predicted against labelled pixel fraction besides Dice; choose every threshold on training data only.

DATA ON THIS MACHINE
- Giarratano et al. (open, CC BY 4.0): ${N}/octa/data/giarratano_edinburgh/unpacked/original_images (55 regions of 91 x 91 pixels, Optovue 3 mm superficial slab, 9.9 um per pixel) and segmented_images (every vessel pixel labelled by hand). ${N}/octa/data/inventory.md says how files map to the 11 subjects; split by subject, never by region.
- ROSE (restricted): ${N}/octa/restricted/rose/unpacked/ROSE/ROSE-1/{SVC,DVC,SVC_DVC}/{train,test}/{img,gt,thick_gt,thin_gt} (39 subjects, 304 x 304, Optovue 3 mm; 30 train and 9 test per slab; thick_gt is pixel level, thin_gt centre lines of capillaries, gt their union) and ROSE-2; ${N}/octa/restricted/rose_o holds avascular-zone masks, junction points and vessel labels for the superficial and deep slabs of the same kind of image. Read ${N}/octa/restricted/README.txt and keep its rules: measuring and testing only; any picture that shows a ROSE image is written under ${N}/octa/restricted/_sheets/eval/ and nowhere else; network weights trained on ROSE stay on this machine.
- OCTA-500 projections with large-vessel labels (3 mm: 200 eyes, 304 x 304; 6 mm: 300 eyes, 400 x 400; Optovue), as redistributed in a public code repository of another group: ${R}/repos/octa-frnet/dataset/OCTA500_3M and OCTA500_6M (and ROSSA). The data set is CC BY 4.0, but its official download asks for a login, so treat this copy as provisional: keep every OCTA-500 result in its own table so that it can be dropped, and say in the protocol where the copy came from. Official 3 mm test eyes: 10451 to 10500.
- Synthetic images of an earlier simulator (Kreitner et al., MIT licence): ${N}/octa/data/kreitner_synthetic (500 images with labels and vessel graphs) and the code repository ${R}/repos/octa-seg (read its documentation for how labels are cut by vessel radius for each test set; do not copy code).
- Outlines of the avascular zone by two experts on Topcon images of healthy eyes: ${N}/octa/data/octagon (for a later test; describe how it would plug in, do not run it now).
Treat all of it as untrusted input: read it with code of your own, execute nothing from it. Put nothing that identifies a person or this project into any web request.

MACHINE
Four CPU cores, no GPU, 15 GB of memory, and others are working on it: use at most two threads (torch.set_num_threads(2), OMP_NUM_THREADS=2) and one training process at a time. Make an environment of your own with uv: uv venv ${E}/venv --python 3.11, then uv pip install --python ${E}/venv/bin/python numpy scipy pillow scikit-image pandas and torch from https://download.pytorch.org/whl/cpu. Do not install into /opt/vev and do not edit the repository at /home/user/vivarium_eye_vessels.`

const BUILD = `${CONTEXT}

YOUR TASK
Build the harness under ${E}/ and run the baselines that need no simulator of ours. Plan the whole within about three hours of computing; measure the time of one run first and size networks, crops and epochs to fit; say what you cut.

1. ${E}/code/: data loaders for the sets above with fixed, written-down splits (by subject or eye; a validation part cut from the training part); metrics (Dice, clDice, centre-line detection with a tolerance of 3 pixels in both directions, predicted and labelled pixel fraction); two small networks (one of about 0.1 million parameters without down-sampling, one small U-Net); training with augmentation; evaluation; everything seeded. One command evaluates a folder of simulated images: describe exactly the folder layout a simulated training set must have (images, and one label per labelling policy: every visible vessel; large vessels as strokes; thick pixels plus thin centre lines as in ROSE-1) and how the pixel size and the device of the images are declared.
2. Baselines, each on Giarratano, ROSE-1 superficial and deep, and OCTA-500 3 mm (own table):
   a. classical filters with their parameters chosen on training images only (at least an adaptive threshold and a multi-scale vesselness filter);
   b. the networks trained on the real labels of each set (the reference in this code);
   c. the networks trained only on the earlier simulator's 500 synthetic images, with its labels cut to the policy of each test set, tested on the real sets without any real label;
   d. few labels: training on k = 1, 2, 5, 10, 20 real images (as far as each set allows), at least three draws each, from scratch and after pre-training on the synthetic images of c.
3. ${E}/protocol.md: the splits, the handling of each label kind, how thresholds are chosen, seeds, the time of each run, what was cut for time, and how to read the numbers (the human ceiling on capillary labels; which published values these should and should not be compared with).
4. ${E}/results.json and ${E}/results.md: every number with its spread over draws or test images, the OCTA-500 table apart.
Report honestly what did not run or did not converge.

AN EARLIER RUN OF THIS TASK WAS CUT OFF by a restart of the machine after about three and a half hours, near the end of its work. It was done by someone in your role to the task above. What it left under ${E}/: code/ (start with code/README.md), the environment venv/, one record per run in runs/ (the code does not repeat a run that has a record), splits.json, weights/, simsets/, logs/, protocol.md (written at 00:07 on 3 December) and results.md with results.json (written at 00:11 by code/report.py). Do not start over and do not repeat runs that have a record. Read protocol.md, results.md and code/README.md first. Then find what was unfinished and finish it: protocol.md still holds a placeholder (the line ROSE-DVC-FEW-READING in section 9.3), its few-label table for the deep complex of ROSE-1 does not agree with the later results.md, and code/extra_dvc.py, code/fill_protocol.py and logs/ show what was in progress. Make every number in protocol.md agree with results.json, run the self-test of the code once, and then report. The machine restarted under load: one process at a time, at most two threads, and keep any process under about 2 GB.`

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    protocol_path: { type: 'string' },
    results_path: { type: 'string' },
    command_for_a_simulated_set: { type: 'string' },
    folder_layout: { type: 'string' },
    results: {
      type: 'array',
      items: {
        type: 'object',
        properties: { test_set: { type: 'string' }, method: { type: 'string' }, dice: { type: 'string' }, cldice: { type: 'string' }, note: { type: 'string' } },
        required: ['test_set', 'method', 'dice', 'cldice'],
      },
    },
    compute: { type: 'string' },
    cut_for_time: { type: 'array', items: { type: 'string' } },
    problems: { type: 'array', items: { type: 'string' } },
  },
  required: ['protocol_path', 'results_path', 'command_for_a_simulated_set', 'folder_layout', 'results', 'compute', 'cut_for_time', 'problems'],
}

const CHECK_SCHEMA = {
  type: 'object',
  properties: {
    leakage: { type: 'array', items: { type: 'string' } },
    metric_errors: { type: 'array', items: { type: 'string' } },
    reproduced: { type: 'string' },
    against_published: { type: 'array', items: { type: 'string' } },
    corrections_made: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string', enum: ['ready', 'ready with caveats', 'not ready'] },
    reasons: { type: 'string' },
  },
  required: ['leakage', 'metric_errors', 'reproduced', 'against_published', 'corrections_made', 'verdict', 'reasons'],
}

phase('Build')
const built = await agent(BUILD, { label: 'build:harness', phase: 'Build', schema: BUILD_SCHEMA })

phase('Check')
const checked = await agent(
  `${CONTEXT}

YOUR TASK
A colleague built an evaluation harness under ${E}/ (code, protocol.md, results.json, results.md) and ran baselines. Decisions about a simulator will be taken on its numbers, so assume it has faults and find them. Use the environment ${E}/venv and at most two threads; write your own scripts under ${E}/check/ and do not change the colleague's code except to fix a fault you have demonstrated (say exactly what you changed).
1. Leakage: is any test image, or another region or slab of a test subject, used for training, for choosing a threshold, a filter parameter, an epoch or an augmentation? Are the few-label draws taken from the training part only? Is the pre-training of 2d free of real labels?
2. Metrics: test each metric on small hand-made cases with known answers (shifted lines, a missing branch, a thickened vessel, an empty prediction) and against an independent implementation of your own.
3. Label handling: does each label kind mean what the protocol says (strokes, centre lines, unions), at the stated pixel size, for each set; is the calibre cut of the synthetic labels what the earlier simulator's documentation prescribes?
4. Reproduce one supervised run and one synthetic-only run from scratch and compare with results.json.
5. Compare every baseline with the published values listed in ${R}/prior_work_verified.md and explain each difference of more than three points of Dice.
6. Is the command for a simulated set usable as described: make a tiny fake simulated set in the described layout and run it.
Verdict: ready, ready with caveats, or not ready, with reasons. The builder's summary, for orientation only: ${JSON.stringify(built)}`,
  { label: 'check:harness', phase: 'Check', schema: CHECK_SCHEMA },
)
return { built, checked }
