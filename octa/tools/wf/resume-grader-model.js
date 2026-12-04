export const meta = {
  name: 'grader-model-for-octa-labels',
  description: 'A model of what graders mark on an OCTA picture: rules fitted on the training parts of the real sets, used to label the simulated pictures, tested by the pre-training harness, and checked independently',
  phases: [
    { title: 'Rules', detail: 'what graders of each real set mark, as rules of the picture; fitted on training parts; simulated pictures labelled by them' },
    { title: 'Trainings', detail: 'networks trained on the relabelled sets, scored on the real development parts; read at the validation parts' },
    { title: 'Check', detail: 'an independent check of the rules, of leaks and of the readings' },
  ],
}

const ARGS = {
 "scratch": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad",
 "notes": "1. Stamp your log by the clock (date -u +%H:%M); this note was written on 3 December at about 19:55 UTC.\n2. On the large2 rule: it was set on the 140 training eyes of OCTA-500; the running experiment's results.json holds its scores on the 10 validation eyes alone (own_validation_part 0.861 and 0.863, graders_validation_part 0.864 and 0.864), so the gain is not an artefact of the eyes it was set on. Its trainings so far are on the pictures of the form 'loss' (r2_units_loss_inner_large2, r2_sprouts_loss_inner_large2). The standard pictures from now on are the form 'all' (every capillary drawn): for OCTA-500 the sets to make are large2 labels on r2_units_all_inner and r2_sprouts_all_inner.\n3. The instrument that rendered these pictures is being fitted again, and the trees near the macula are being redesigned (both change which vessels a picture shows and how bright); nothing of that is yours. But it is a reason more to make the rules read the PICTURE: a rule that follows the picture stays right when the renderer changes; a rule that follows the lumen does not. Say in your answer which parameters of each rule are numbers of a real set's graders (they stay) and which depend on how the present renderer draws a vessel (they must be set again when it changes).\n4. The machine is busy (a load of 5 to 7 on four processors): expect everything to take twice as long as on a free machine; write the log entry of each step before the next.\n5. The pictures of ROSE-1 and their labels may be read from the training folder only (scans 01 to 25 for fitting, 26 to 30 for the one reading); everything image-like that you derive from them goes under octa/restricted/grader/ and nowhere else; say in your answer which files those are."
}

const N = ARGS.scratch
const O = N + '/octa/grader'
const E = N + '/octa/eval'
const S = N + '/octa/round2/judging/sets'
const T = N + '/octa/round2/judging/transfer'
const NOTES = ARGS.notes ? '\nNOTES FROM THE COORDINATOR AT LAUNCH (newer than everything above; where they differ, the notes hold)\n' + ARGS.notes + '\n' : ''

const CONTEXT = `You work on a research code base that simulates OCT angiography (OCTA) pictures of the healthy human macula with labels, to pre-train image-analysis networks. Whether the simulator is good enough is measured by a harness: a small network is trained on simulated pictures and their labels ALONE and scored on real, hand-labelled pictures.

WHAT THE HARNESS HAS SHOWN (today, 22 of 54 trainings of the experiment under ${T}/; its own numbers, not verified yet: ${T}/results.md, log.md)
- Dice when the network marks as much as the graders, best classical filter in brackets. OCTA-500, large vessels (0.812): a set whose large-vessel label follows what the picture shows ("large2": a vessel is marked where its ridge stands out from the picture, with a stroke as wide as it looks) 0.867 and 0.868 (0.861 to 0.864 on the validation eyes the rule was not set on); the same pictures with a label cut by lumen 0.825 to 0.831; pictures of the superficial slab alone 0.79 to 0.80. ROSE-1 superficial, all vessels (0.740): every simulated set 0.691 to 0.704. Giarratano regions, all vessels (0.861): 0.838 to 0.856. ROSE-1 deep, centre lines (cl-F1 0.367): the pilot's sets 0.14 to 0.22.
- So the label rule moved the score by 4 points where it was changed, the slab by 3, and four different capillary patterns lie within 0.2 points of each other on ROSE-1 and within 2 on Giarratano.
- Where capillaries enter the label the simulated labels are known to mark other things than graders do: on a simulated superficial slab the label of thick vessels covers 0.245 of the picture where ROSE-1's graders cover 0.157, the label of thin lines holds 17 to 18 mm/mm2 of line where the graders' holds 10.0, and on the deep slab 2.7 to 3.1 against 1.1 (${S}/log.md, ${S}/work/set_labels.json and real_labels.json).
THE HYPOTHESIS OF THIS EXPERIMENT: a label that marks what a grader would mark on that picture (vessels where they can be seen, as wide as they look, capillaries only where a person would trace them) closes most of the remaining gap on the capillary-level tests, as it did for large vessels.

WHERE THINGS ARE (N = ${N})
- The harness: ${E}/ (protocol.md: read sections 2, 3, 6 and 9.4; code/evaluate_simulated.py and datasets.py; splits.json). Tests and label policies: giarratano (labels/all: every visible vessel as pixels), octa500_3m (labels/large: large vessels as strokes; pictures are maximum projections of the inner retina), rose1_svc (union of labels/thick, the wider vessels as pixels, and labels/thin, centre lines one pixel wide), rose1_dvc (labels/thin grown by one pixel; score cl-F1 at 3 px). Section 6 gives the folder layout of a set and the command; --dev scores on the real training and validation parts and never touches a test part.
- TRAINING PARTS PROPER, the only real labels a rule may be fitted on (datasets.load(name, "train")): Giarratano regions 1 to 21; ROSE-1 scans 01 to 25 of the training folder (superficial thick and thin, deep); OCTA-500 3 mm 10301 to 10440. VALIDATION PARTS, on which a fitted rule is read and nothing is fitted (not even a label fraction): Giarratano 22 to 30, ROSE-1 26 to 30, OCTA-500 10441 to 10450. TEST PARTS are never opened by you: Giarratano 31 to 55, the ROSE-1 test folder, OCTA-500 10451 to 10500.
- The simulated sets: ${S}/ (README.md, log.md, code/, work/). Every set is 96 pictures (24 eyes, four acquisitions) with labels in the harness's layout; the names say pattern (units, sprouts, lobules, fitted), form (all: every capillary drawn; loss: a stand-in loss of capillaries) and slab (svc superficial, dvc deep, inner both). The set maker's second rule for large vessels, and how it was set on real training pictures and carried to a network, is in log.md from 13:31 to 15:50 and in work/large2/. work/ also holds the networks and what was kept of each rendering (kept/, records/): find out what truth is stored per picture (centre lines, lumens, kinds, the noise-free signal) before you design anything.
- The training queue of the running experiment: ${T}/code/run_queue.py (one training at a time, never beside another process that has PyTorch loaded, resumable). It is running until about 22:30 UTC and has priority over everything on the machine.

RULES
- ROSE-1 and ROSE-O are released for academic research only and under the project's data-use rules: measuring and calibrating are allowed; NO ROSE image or label, whole or in part, in any sheet, figure or file outside ${N}/octa/restricted/; numbers may be reported. Whatever you derive from ROSE that is an image or a per-pixel array is written under ${N}/octa/restricted/grader/ only. Networks here are trained on simulated pictures alone; no network is trained or fine-tuned on a ROSE picture.
- Label rules come from training parts only (protocol, section 6). A set whose rule changes after it has been scored on real pictures gets a new tag.
- A rule may use only what a grader has: the picture as exported. On simulated pictures the truth of the network may be used for ONE thing: to take away marks that lie on no vessel. It must not add a vessel the rule did not mark, and must not decide a vessel's class or stroke from its lumen.
- A measure or a rule is worth nothing until it has returned a planted answer: lines of known place, width and contrast in noise of known level, and the rule gives back what a person would trace of them.
- Your folder is ${O}/ (code/, out/, sheets/, log.md). Keep a running log with the clock (date -u +%H:%M): question, run, result in numbers, reading. If you are restarted, read log.md and go on from it.
- The machine has four processors and is shared with seven other experiments. One computation at a time, with nice -n 15, one thread (OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1). Trainings are the exception: they go through a queue (see the task), one at a time, at nice 5, and NEVER beside another process that has PyTorch loaded. Write at most 1.5 GB; delete intermediates.
- Look for ${O}/NOTE_FROM_THE_COORDINATOR_<time>.md when you start, before you write sets, and before you write your answer.
- Plain words. Say what you did not do. No composite score.
${NOTES}`

phase('Rules')
const rules = await agent(
  `${CONTEXT}

YOUR TASK (stage 1 of 3): the grader model, and the simulated sets labelled by it. About three hours.
1. What graders of each set mark. On the TRAINING parts only, measure the labels against their own pictures: which lines of a picture are in the label and which are not (by brightness of the ridge against its surroundings, by length and continuity, by width, by distance to the avascular zone and to the edge), how wide a stroke is drawn against how wide the vessel looks, where a centre line begins and ends, what the two ROSE-1 classes (thick as pixels, thin as centre lines) were decided by, and how the deep labels of ROSE-1 relate to the deep picture (they hold 1.1 mm/mm2 of line: the clearest vessels only). Put numbers on each.
2. The rules. For each label kind (Giarratano "all"; ROSE-1 "thick" and "thin" of the superficial slab; ROSE-1 "thin" of the deep slab; OCTA-500 "large" exists as large2: take it over, check it, do not refit it) write a rule of the picture with few parameters that marks what those graders mark. Fit its parameters on the training part by applying the rule to the REAL pictures. A rule's false marks on noise do not matter (on a simulated picture the truth removes them), so do not fit on Dice alone: fit on how much of the graders' label the rule finds, on the label it would leave after false marks are removed (marked fraction, length of line per area, distribution of stroke widths, share of thick), and state the cost before you fit. Then read each fitted rule ONCE on the validation part and report both parts.
3. Planted tests of each rule, and one test of the whole idea on real data: with the graders' label of a training picture standing in for the truth (marks of the rule that lie on no labelled vessel removed), how close does the rule's label come to the graders' own? That number bounds what a simulated label can be.
4. Label the simulated pictures. For the sets of two patterns (units and sprouts) in the form "all": the superficial slab for the Giarratano and ROSE-1 superficial policies, the deep slab for the ROSE-1 deep policy, and the slab of both for OCTA-500 with large2; pictures are the ones on disk (no new rendering), labels are the rule applied to the picture with marks on no vessel removed. Write them as new sets with new tags (g1_<pattern>_<slab>) in the harness's layout under ${O}/sets/, each passing the harness's own check. Beside every set: its label statistics next to the real training part's, and next to the label the set had before.
5. A sheet for people (no ROSE image): for two simulated pictures of each slab, the picture, the old label, the new label; and for two Giarratano training regions the picture, the graders' label, the rule's marks.
6. Variants worth a training: at most two per label kind (for example a stricter and a looser cut of what is visible), as further sets, each with the reason why it might matter.
DELIVER ${O}/: code/ with tests, out/ (fitted parameters as JSON, tables), sheets/, sets/, log.md and rules_answer.md (not named report.md): the rules in words and formulas with their parameters and what each was fitted on, the table of real against rule on training and validation parts, the bound of point 3, the sets and their statistics, what is not done. Return the same in short, with the list of sets and the trainings you propose in order of weight.`,
  {
    label: 'grader:rules', phase: 'Rules',
    schema: {
      type: 'object',
      properties: {
        summary: { type: 'string' },
        what_graders_mark: { type: 'array', items: { type: 'object', properties: { set: { type: 'string' }, label_kind: { type: 'string' }, findings: { type: 'string' } }, required: ['set', 'label_kind', 'findings'] } },
        rules: { type: 'array', items: { type: 'object', properties: { label_kind: { type: 'string' }, rule: { type: 'string' }, parameters: { type: 'string' }, fitted_on: { type: 'string' }, training_part: { type: 'string' }, validation_part: { type: 'string' }, bound_with_graders_label_as_truth: { type: 'string' } }, required: ['label_kind', 'rule', 'parameters', 'fitted_on', 'training_part', 'validation_part', 'bound_with_graders_label_as_truth'] } },
        sets: { type: 'array', items: { type: 'object', properties: { tag: { type: 'string' }, path: { type: 'string' }, pictures_from: { type: 'string' }, label_statistics: { type: 'string' }, passes_the_harness_check: { type: 'boolean' } }, required: ['tag', 'path', 'pictures_from', 'label_statistics', 'passes_the_harness_check'] } },
        proposed_trainings: { type: 'array', items: { type: 'string' } },
        files: { type: 'array', items: { type: 'string' } },
        not_done: { type: 'array', items: { type: 'string' } },
      },
      required: ['summary', 'what_graders_mark', 'rules', 'sets', 'proposed_trainings', 'files', 'not_done'],
    },
  })

phase('Trainings')
const runs = await agent(
  `${CONTEXT}

YOUR TASK (stage 2 of 3): train on the relabelled sets and read the result. About two hours, most of it the queue.
A colleague made the grader model and the sets: ${O}/ (rules_answer.md, sets/, out/, log.md). The colleague's summary, to be checked as you use it and not trusted: ${JSON.stringify(rules)}
Work in ${O}/runs/ (code/, logs/, log.md).
1. Before the first training: run the harness's check on every set you are going to train on; read two labels of each set against their pictures yourself (numbers: marked fraction, line length, stroke width); and make sure no other training runs (ps for processes that have PyTorch loaded; the queue under ${T}/ should have ended by about 22:30 UTC: if it is still running, WAIT for it, do not start beside it, and do not stop it).
2. A queue of your own, built like ${T}/code/run_queue.py (resumable, one training at a time, a lock, never beside another process with PyTorch, nice -n 5, one thread, no check of the load): each job one set on one real test with one seed, development mode (--dev), the harness as it is, tags as the sets' names. Order, so that an early stop still answers the first questions: seed 0 of the main set of each label kind on its test (Giarratano, ROSE-1 superficial, ROSE-1 deep, OCTA-500) for both patterns; then seed 1 of the same; then the variants, seed 0. At most 30 trainings.
3. Read every result three ways, as the experiment under ${T}/ does (use its rescore and report code where it fits, and say so): at the network's own threshold, at the graders' marked fraction, and on the VALIDATION part alone; beside the same pictures with their old labels (rows of ${T}/results.md), the best filter, the null set and the earlier simulator. A difference under the spread between two seeds is no difference.
4. Say for each label kind whether the hypothesis holds: did the label that follows the picture move the score, by how much against the spread between seeds, at the own threshold and at equal marked fraction; what the networks now mark on real pictures against what graders mark (marked fraction, missed label, marks outside the label); and where it did not help, what the pictures or the labels still differ in.
DELIVER ${O}/runs/runs_answer.md with the table and a chart file (PNG, numbers only), and out/results.json. If the queue is not through at your deadline, deliver what is there, name the jobs that are missing, and leave the queue running. Return the same in short.`,
  {
    label: 'grader:runs', phase: 'Trainings',
    schema: {
      type: 'object',
      properties: {
        summary: { type: 'string' },
        table: { type: 'array', items: { type: 'object', properties: { test: { type: 'string' }, set: { type: 'string' }, seeds: { type: 'string' }, own_threshold: { type: 'string' }, at_graders_fraction: { type: 'string' }, validation_part: { type: 'string' }, same_pictures_old_label: { type: 'string' }, best_filter: { type: 'string' } }, required: ['test', 'set', 'seeds', 'own_threshold', 'at_graders_fraction', 'validation_part', 'same_pictures_old_label', 'best_filter'] } },
        hypothesis_by_label_kind: { type: 'array', items: { type: 'object', properties: { label_kind: { type: 'string' }, verdict: { type: 'string' }, evidence: { type: 'string' } }, required: ['label_kind', 'verdict', 'evidence'] } },
        missing_jobs: { type: 'array', items: { type: 'string' } },
        files: { type: 'array', items: { type: 'string' } },
        not_done: { type: 'array', items: { type: 'string' } },
      },
      required: ['summary', 'table', 'hypothesis_by_label_kind', 'missing_jobs', 'files', 'not_done'],
    },
  })

phase('Check')
const check = await agent(
  `${CONTEXT}

YOUR TASK (stage 3 of 3): check, independently, the grader model and what was concluded from the trainings. About ninety minutes.
Two colleagues did the work: the rules and sets in ${O}/ (rules_answer.md) and the trainings in ${O}/runs/ (runs_answer.md). Their summaries, for orientation only and not to be trusted: rules: ${JSON.stringify(rules)} runs: ${JSON.stringify(runs)}
Work in ${O}/verify/ (code/, out/, log.md); do not change their files; start no training beside another one (if you need one, queue it as the colleague did, one at a time, nice -n 5).
1. Leaks. Did any code of theirs open a validation part before a rule was fixed, or a test part at all (read the code that lists files; the logs; file times of out/)? Is any parameter of a rule a number of the validation part? Does a rule use anything a grader does not have (the noise-free signal, a lumen, a kind, a depth), and does the truth do anything but remove marks on no vessel? Did a set keep its tag after its rule changed?
2. The rules on real pictures, with code of your own that imports nothing of theirs: for one label kind of each real set, apply the rule as written in rules_answer.md to five training pictures and say whether the stated numbers come out; then the planted cases of your own.
3. The sets. For three sets, recompute the label of four pictures from picture and truth by the rule as written and compare with the files; hold the label statistics against the real training part yourself.
4. The readings. Score two of the saved networks again from their weights with your own scoring code (Dice at a threshold and at the graders' marked fraction; cl-F1 for the deep test) on the development part and on the validation part alone; then try to refute each verdict: is a difference larger than the spread between seeds; is it a difference of the label or of the threshold; would the old label with the threshold moved do the same; does the gain sit on the validation part too; is the comparison with the filter like for like (the filter's parameters were searched on development pictures)?
5. What a network trained on the new labels gets wrong on real pictures, in numbers: what graders marked and it missed, by brightness and width; what it marked outside the label.
DELIVER ${O}/verify/verify_answer.md: the verdict in brief, what stands, what does not, a table of faults (severity A the conclusion does not follow, B wrong number, C weak evidence, D minor; evidence; remedy), what has to be done before the label rules go into the specification, and the limits of your own check. Return the same in short.`,
  {
    label: 'grader:verify', phase: 'Check',
    schema: {
      type: 'object',
      properties: {
        summary: { type: 'string' },
        stands: { type: 'array', items: { type: 'string' } },
        does_not_stand: { type: 'array', items: { type: 'string' } },
        faults: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string' }, fault: { type: 'string' }, evidence: { type: 'string' }, remedy: { type: 'string' } }, required: ['severity', 'fault', 'evidence', 'remedy'] } },
        before_the_specification_changes: { type: 'array', items: { type: 'string' } },
        limits: { type: 'array', items: { type: 'string' } },
      },
      required: ['summary', 'stands', 'does_not_stand', 'faults', 'before_the_specification_changes', 'limits'],
    },
  })

return { rules, runs, check }
