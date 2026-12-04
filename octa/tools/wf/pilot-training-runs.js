export const meta = {
  name: 'pilot-training-runs',
  description: 'Pilot of the main test: train the harness network on each prototype training set, score on the real development parts, compare with filter, null set and earlier simulator, then verify independently',
  phases: [
    { title: 'Run', detail: 'development-mode runs of every set, a second seed where tests discriminate, the reverse test, the report' },
    { title: 'Verify', detail: 'tables recomputed from the records, one run reproduced, predictions looked at' },
  ],
}

const N = args.scratch
const E = N + '/octa/eval'
const P = N + '/octa/pilot'
const NOTES = args.notes || ''
const SCOPE = args.scope
  ? `\nSCOPE OF THIS RUN, set by the coordinator; where it differs from the numbered steps below, the scope holds:\n${args.scope}\n`
  : ''

const CONTEXT = `THE PROJECT
A Python package simulates the blood vessels of the healthy human retina and is being extended with capillary beds, depth and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images with exact labels can pre-train machine-learning algorithms. Nothing of that is in the package yet; there are prototypes: three designs of the capillary beds (mesh, units, growth) and two of the instrument (physics: a thin volume; export: steps in the plane of the picture). Two blind panels and an independent measurement have since shown that none of them passes for real: the thin-volume instrument draws capillaries too dim, the picture-plane one draws every capillary and too bright, and the beds are closed regular meshes where real pictures show broken, dotted capillaries.

THE PILOT
Before one design of each kind is built: does a network trained only on images from these prototypes do better on real labels than a classical filter, than a set without anatomy and than the earlier public simulator; which combination does best; how much do the capillaries matter? 18 training sets were made for this (${P}/sets.md describes them, ${P}/check.md is the independent check of them; read both in full): 32 eyes x 4 acquisitions, Optovue AngioVue 3 mm geometry, the three capillary designs and trees only through both instruments, and the design mesh without twigs under 12 um through the thin-volume instrument; each as a superficial set (name ending _svc) and a deep set (_dvc), with labels in the policies of the real label sets.
${NOTES}

THE HARNESS
${E}/ (code/README.md, protocol.md; read sections 6, 9.3, 9.4 and 11 of the protocol). It has just been corrected and verified: the bar "best filter" comes from a joint search, a null set (random curves, no anatomy) has its own row, and a development mode scores a simulated-only network on the real training and validation parts so that the test parts stay unseen. The bar on the development parts is in ${E}/results_dev.md. The command for one set:
  OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 ${E}/venv/bin/python -I ${E}/code/evaluate_simulated.py --set /absolute/path/to/SET --tag NAME --nets unet --dev --seeds 0 --tests giarratano,rose1_svc,octa500_3m     (a superficial set)
  ... --tests rose1_dvc     (a deep set)
Every simulated set is trained for 2,000 steps; a training takes four to five minutes under load.

RULES
- Development mode only. No pilot set is scored on a test part, and no few-label run is made: the prototypes are not final, and the test parts are kept for the final comparison.
- Machine: four cores, 15 GB of memory, other jobs running; the machine restarted once under load. At most two training processes at a time, each with one thread, and only one while the load average is above 3. Every queue resumable (a run that has a record is not repeated). Keep processes under about 2 GB.
- The ROSE data under ${N}/octa/restricted are restricted (read its README.txt): numbers only; any picture that shows a ROSE image goes under ${N}/octa/restricted/_sheets/pilot/ and nowhere else; no weights of a network that saw ROSE images or labels are kept.
- Do not change the harness's code, the pilot sets or the repository. Write under ${P}/runs_work/ and ${P}/ (results files) only; the harness writes its own records under ${E}/runs_dev/.
- Keep a running log of every hypothesis, what you ran and what came out: ${P}/runs_log.md.`

const RUN_SCHEMA = {
  type: 'object',
  properties: {
    results_path: { type: 'string' },
    table: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          set: { type: 'string' },
          test: { type: 'string' },
          score: { type: 'string', description: 'primary score on the development part: mean, spread, seeds' },
          predicted_against_labelled_fraction: { type: 'string' },
          against_filter: { type: 'string' },
          against_null: { type: 'string' },
          against_earlier_simulator: { type: 'string' },
        },
        required: ['set', 'test', 'score', 'predicted_against_labelled_fraction', 'against_filter', 'against_null', 'against_earlier_simulator'],
      },
    },
    effects: { type: 'array', items: { type: 'string' }, description: 'capillary design, instrument, capillaries against trees only, thin twigs: each with its size, the tests it shows on and whether it exceeds the spread between seeds' },
    reverse_test: { type: 'string' },
    what_the_networks_get_wrong: { type: 'array', items: { type: 'string' } },
    answer: { type: 'string', description: 'the three questions of the pilot answered in plain words, with what the pilot cannot say' },
    not_run: { type: 'array', items: { type: 'string' } },
    compute: { type: 'string' },
  },
  required: ['results_path', 'table', 'effects', 'reverse_test', 'what_the_networks_get_wrong', 'answer', 'not_run', 'compute'],
}

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    tables_reproduced: { type: 'string' },
    test_parts_unseen: { type: 'string' },
    run_reproduced: { type: 'string' },
    effects_that_stand: { type: 'array', items: { type: 'string' } },
    effects_that_do_not_stand: { type: 'array', items: { type: 'string' } },
    faults: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'tables_reproduced', 'test_parts_unseen', 'run_reproduced', 'effects_that_stand', 'effects_that_do_not_stand', 'faults', 'verdict'],
}

phase('Run')
const run = await agent(
  `${CONTEXT}

YOUR TASK: run the pilot and report what it says.
${SCOPE}
1. Check each set with --check-only, then run every set that the check of the sets calls fit, in development mode with seed 0: the superficial sets on giarratano, rose1_svc and octa500_3m, the deep sets on rose1_dvc (leave out the two trees-only deep sets, whose labels are empty; say so). Use tags that name the set. Order the queue so that an early stop still leaves a comparison: first all superficial sets on octa500_3m and rose1_svc (the two tests that separate a simulator from the null set), then giarratano, then the deep sets.
2. A second seed (--seeds 1) for every superficial set on octa500_3m and rose1_svc, so that a difference between sets can be held against the spread between seeds. A third seed for the two best and the two worst sets if time allows.
3. The reverse test: train the harness's U-Net on the real Giarratano training labels (every visible vessel; open data) and, separately, on the OCTA-500 training labels (large vessels), with the harness's own training function and settings, and apply each network to the simulated superficial pictures of every set: Dice against the set's own label of the same policy, and predicted against labelled fraction. A simulated picture that a network trained on real pictures reads as it reads real ones is in its distribution; where it is not, look at what the network marks and misses in the simulated pictures. Do not use ROSE for this test.
4. For the best and the worst superficial set and one deep set, look at predictions on real development images (Giarratano regions may be shown in sheets under ${P}/runs_sheets/; pictures with ROSE images only under the restricted sheets folder) and say what the network trained on simulated pictures marks that the grader did not, and misses that the grader marked.
5. Report ${P}/results.md and ${P}/results.json: a table per test with every set, the bar (best filter, null set, earlier simulator; all real labels where given) and the differences on the same images; the effect of each factor (capillary design; instrument; capillaries against trees only; with and without thin twigs), each with its size on each test and the spread between seeds beside it; the predicted against the labelled pixel fractions and how much of a set's Dice is label policy rather than picture (the sets' labels mark more than the graders did: ${P}/sets.md gives the fractions); the reverse test; and a plain answer to the three questions of the pilot, with what this pilot cannot say (uncalibrated instruments, label rules not tuned, development parts, one network).
Say what was not run.`,
  { label: 'run:pilot', phase: 'Run', schema: RUN_SCHEMA },
)

phase('Verify')
const verified = await agent(
  `${CONTEXT}

YOUR TASK: verify the pilot's report before conclusions are drawn from it.
A colleague ran the pilot: ${P}/results.md, results.json, runs_log.md, the records under ${E}/runs_dev/. The colleague's summary, for orientation only: ${JSON.stringify(run)}
${SCOPE ? 'The colleague was given this scope, so runs outside it are not missing:' + SCOPE : ''}
Assume there are faults. Write your scripts under ${P}/verify/.
1. Recompute every table of results.md from the run records with code of your own: scores, spreads, differences on the same images.
2. For every record: what was trained on, what the threshold came from, what was scored. Is any test image scored, any real label used in training a simulated-only network, any few-label run made?
3. Train one run again from scratch (a set of your choice on octa500_3m) and compare per image.
4. For each effect the report claims (design, instrument, capillaries, twigs): is it larger than the spread between seeds and consistent across the tests and both instruments, or does it rest on one seed, one test or one instrument? Is a difference attributed to the picture really one of label policy (compare predicted and labelled fractions; where the labels of two sets differ in fraction, say how much of the Dice difference that alone explains, by scoring the two networks at thresholds that give the same predicted fraction)?
5. The reverse test: was any ROSE data used; are its numbers what the weights give?
6. Does the answer to the three questions follow from the tables? What does the report claim that the evidence does not carry?
Deliver ${P}/verify.md with a verdict.`,
  { label: 'verify:pilot', phase: 'Verify', schema: VERIFY_SCHEMA },
)

return { run, verified }
