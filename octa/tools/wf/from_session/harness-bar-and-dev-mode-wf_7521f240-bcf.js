export const meta = {
  name: 'harness-bar-and-dev-mode',
  description: 'Correct the bar of the evaluation harness (filter search, a null row), add a development mode that keeps the test parts unseen, then verify independently',
  phases: [
    { title: 'Fix', detail: 'joint filter search, null set, development mode, seeds' },
    { title: 'Verify', detail: 'an independent reader re-derives the changed rows and tries the new mode' },
  ],
}

const N = args.scratch
const E = N + '/octa/eval'

const CONTEXT = `THE PROJECT
A Python package simulates the blood vessels of the healthy human retina and is being extended so that simulated en face OCT angiography (OCTA) images with exact labels can pre-train machine-learning algorithms. A harness tests whether training on simulated images helps on real, hand-labelled OCTA: ${E}/ (code/ with README.md, protocol.md, results.md, results.json, one record per run in runs/, worklog.md). It was built by one colleague and then checked by another, whose verdict was "ready with caveats". The whole verdict, with evidence and file names, is ${E}/check/verdict_of_the_check.json (keys leakage, metric_errors, reproduced, against_published, corrections_made, reasons), the checker's log is ${E}/check/worklog.md and the checker's scripts and outputs are in ${E}/check/ and ${E}/check/out/.

A pilot is waiting to use the harness: 18 simulated training sets made from prototypes (described in ${N}/octa/pilot/sets.md; do not touch them). Choices between designs will be made on the numbers of this harness, so its bar has to be right first.

MACHINE AND RULES
- Four cores, no GPU, 15 GB of memory, other jobs running, and the machine restarted once under load: one training process at a time, one thread (OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 was up to four times faster than two under load), keep any process under about 2 GB, and make every queue resumable (a run that has a record is not repeated).
- Environment: ${E}/venv/bin/python, run with -I. Do not edit the repository at /home/user/vivarium_eye_vessels.
- The ROSE data under ${N}/octa/restricted are restricted (read its README.txt): numbers only; any picture that shows a ROSE image goes under ${N}/octa/restricted/_sheets/eval/ and nowhere else; no weights of a network that saw ROSE images or labels are kept.
- Keep a running log of what you try and find (append to ${E}/worklog.md or write your own beside your scripts).`

const FIX_SCHEMA = {
  type: 'object',
  properties: {
    changed_files: { type: 'array', items: { type: 'string' } },
    filter_rows: { type: 'string', description: 'the best filter per test set before and after, with the search that gave it' },
    null_row: { type: 'string', description: 'what the null set is and its scores on each test set' },
    dev_mode: { type: 'string', description: 'the exact command of the development mode, what it scores on, where its records and tables go' },
    baselines_in_dev_mode: { type: 'string', description: 'the bar on the development parts: best filter, null set, earlier simulator, all real labels where that is meaningful' },
    seeds: { type: 'string' },
    checks_passed: { type: 'string' },
    not_done: { type: 'array', items: { type: 'string' } },
  },
  required: ['changed_files', 'filter_rows', 'null_row', 'dev_mode', 'baselines_in_dev_mode', 'seeds', 'checks_passed', 'not_done'],
}

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    filter_rows_reproduced: { type: 'string' },
    null_row_reproduced: { type: 'string' },
    dev_mode_sound: { type: 'string', description: 'does the development mode keep every test image out of training, thresholds and scores, and are its records kept apart' },
    old_records_intact: { type: 'string' },
    faults: { type: 'array', items: { type: 'string' } },
    corrections_made: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string', enum: ['ready', 'ready with caveats', 'not ready'] },
    reasons: { type: 'string' },
  },
  required: ['filter_rows_reproduced', 'null_row_reproduced', 'dev_mode_sound', 'old_records_intact', 'faults', 'corrections_made', 'verdict', 'reasons'],
}

phase('Fix')
const fixed = await agent(
  `${CONTEXT}

YOUR TASK: make the changes that the checker's caveats call for, in the harness itself, so that the pilot can start.
Read the verdict in full first, then code/README.md and the protocol.
1. The bar "best filter" (caveat 1). filters._search chooses parameters and cut without the removal of small components and tries the smallest component only afterwards; searched jointly on the same grid and training images the best filter is better on OCTA-500 and ROSE-1 superficial (the checker's numbers: ${E}/check/out/filters_joint_search.json and filters_joint_paired.py). Make the search joint, run the filter rows again for all four test sets (keep the old records under another name, do not delete them), and rebuild results.md, results.json and the sentences of the protocol that quote the filters (section 9.3 says the earlier simulator is level with the filter on OCTA-500; say what holds now).
2. A null row (caveat 2). Add a simulated set that holds no anatomy, in the layout of section 6 of the protocol and as a documented, reproducible script under code/: images of random bright curves on noise with the four label policies, a few hundred images at 9.87 um per pixel. Evaluate it like any simulated set (without real labels, on all four tests; with few labels on Giarratano only) and give it its own rows in the tables, named so that nobody takes it for a simulator. The checker's quick version (11 images, ${E}/check/make_fake_set.py) scored Dice 0.714 on Giarratano, 0.606 on ROSE-1 superficial and 0.388 on OCTA-500; yours need not match it, but say how it compares.
3. A development mode (caveat 3). Add to evaluate_simulated.py a mode that scores a simulated-only network on the real training and validation parts of each test set instead of the test part (the network has seen no real label, so these parts are unseen data for it), writes its records under names that cannot be confused with test records, and builds its own tables (results_dev.md and results_dev.json) without touching results.md. No few-label runs in this mode. Give the bar in this mode too, computed once: the earlier simulator's network (from the saved weights where they exist), the null set, and the best filter (its parameters were chosen on the training part, so its development score is optimistic: say so in the table). The test parts stay for the final comparison of a few chosen sets.
4. Seeds and steps (caveat 4). Let the command take a seed (records of different seeds side by side; tables give the mean and the spread over seeds where more than one exists) and make sure the number of steps is recorded in every row. Do not change the default number of steps.
5. Few labels (caveat 5). Where two simulated sets are compared with few labels, the table should also give their paired difference on the same draws. Add that to report.py for any two tags named on its command line.
6. Fix the loose sentence the checker names in caveat 6, and say in the protocol that label rules of simulated sets are to be set from training parts only.
After every change run code/selftest.py and code/check_protocol.py --data, and keep the described sequence (report.py, fill_protocol.py, check_protocol.py) working. Do not change training, metrics or splits. Say exactly which files you changed and what you did not get to.`,
  { label: 'fix:harness', phase: 'Fix', schema: FIX_SCHEMA },
)

phase('Verify')
const verified = await agent(
  `${CONTEXT}

YOUR TASK: verify changes that a colleague just made to the harness, before a pilot of 18 simulated sets is scored with it.
The colleague's account, for orientation only: ${JSON.stringify(fixed)}
Assume there are faults. Write your scripts under ${E}/verify/. You may correct a fault you have demonstrated (say exactly what you changed).
1. Filter rows: with code of your own, search parameters, cut and smallest component jointly on the training part of each test set on the harness's grid and score the test part: do you get the new rows? Is any test image used in the search?
2. Null set: make it again from its script with the stated seed: identical files? Do its rows come out again when one of them is trained again? Is it really free of anatomy and of real data?
3. Development mode: for every record it wrote, list what was trained on, what the threshold came from and what was scored: is any test image scored or used, are the development records kept apart from the test records (file names, tables), and does results.md still hold exactly the test rows it held before plus the changed filter rows and the null rows? Run the mode once on the earlier simulator's set and compare with the colleague's bar.
4. Old records: are the records behind the unchanged rows byte for byte what they were (${E}/check/out holds md5 sums and copies from the earlier check)?
5. The described sequence (report.py, fill_protocol.py, check_protocol.py --data) and selftest.py: do they pass from a clean start?
6. Try to misuse the new options: a seed that collides with an existing record, the development mode together with few labels, a tag that looks like a baseline.
Verdict: ready, ready with caveats, or not ready, with reasons.`,
  { label: 'verify:harness', phase: 'Verify', schema: VERIFY_SCHEMA },
)

return { fixed, verified }