export const meta = {
  name: 'transfer-by-trees',
  description: 'E33: does the sunburst of vessels near the macula matter for pre-training? Training sets that differ only in the trees (engine as it is, the studied closing stage, the bounded stage with a slack), networks trained on each, scored on real validation parts',
  phases: [
    { title: 'Build', detail: 'rules of reading fixed in writing first; the same eyes grown three ways; beds, pictures, labels, sets; trainings in a queue; tables' },
    { title: 'Verify', detail: 'independent: the sets differ in the trees and in nothing else, the guards hold, the numbers and the reading are right' },
  ],
}

const N = args.scratch
const M = N + '/octa/macula'
const F = M + '/transfer_by_trees'
const E = N + '/octa/eval'
const G = N + '/octa/grader'
const NOTES = args.notes ? '\nNOTES FROM THE COORDINATOR (newer than everything above; where they differ, the notes hold)\n' + args.notes + '\n' : ''

const CONTEXT = `THE PROJECT
A Python package simulates the development of the blood vessels of the healthy human retina: for one eye (one seed) the arteriole tree and the venule tree, grown by a growth engine and judged at the scale of fundus photographs. It is being extended with capillary beds, the depth of vessels and a model of an OCT angiography (OCTA) instrument, so that simulated OCTA pictures with exact labels can PRE-TRAIN machine-learning algorithms. That use is the measure of this experiment.

WHAT IS KNOWN
- Near the macula the trees of the engine are a sunburst: many straight vessels of middle width aimed at the fovea (about 24 vessels of 20 um and more run into the 3 mm field where 14 to 18 are described; on rendered pictures 32 to 38 bright lines cross the circle of 1.2 mm about the fovea where real scans show 20.0 +- 4.1, and 11 to 12 spokes where real scans show 4.0 +- 2.0; the count of bright lines hangs on an instrument number that is not fitted yet).
- An engine study built a closing stage that thins the sunburst (variant S: ${M}/engine/engine_answer.md). Its independent check found what S costs: a wide vessel at the rim of the avascular zone in about a third of the eyes, photographed vessels that vanish, thin vessels turned round the fovea (${M}/engine_verify/).
- A bounded form was then built and judged (${M}/bounded/build/bounded_answer.md; one of its two independent checks is in: ${M}/bounded/verify_look/verify_look.md; the other may be under ${M}/bounded/verify_counts/ by the time you read this: read what is there). The strict bound (B-, B0) keeps every photographed vessel and IS the unchanged eye to the eye. The bound with a slack of 0.3 (B*, variants/Bs.json) gains about half of S on the node table and less in pictures, costs 11 to 16 % of the drawn length near the macula and opens bare areas in 5 of 12 eyes. NO LOOK AT ANY SCALE finds a changed eye nearer a real macula than the unchanged one, and the checker's advice is: before any of it is used, one pre-training run on each. This experiment is that run.
- The engine of the package is the one a blind panel judged at fundus scale. A change of it changes every eye and needs that judgement again. So the question is whether the change is worth it FOR THE USE: if networks trained on the three kinds of eyes do not differ on real labels, the engine stays as it is and the sunburst is written down as a known difference.

THE MACHINERY THAT EXISTS (read before you build; use it, do not rebuild it)
- The patched copy of the engine with all variants: ${M}/bounded/build/ (src/ is the engine with the option, off by default and then the pinned engine to the last bit; variants/U.json, S.json, Bs.json and the others; code/grow.py, code/octa_field.py, code/octa_eye.py and code/octa_step.sh grow an eye under a variant and build its 3 mm network at the fovea with the engine study's copy of the bed generator, ${M}/engine/bed_proto; py.sh, pyp.sh, pys.sh are its wrappers; its log.md says what each step costs: 11 to 13 s a field).
- The training sets that the tests so far used, and the code that made them: ${N}/octa/round2/judging/sets/ (README.md first: 26 sets of 96 pictures of 24 eyes through the renderer of round 2, ${N}/octa/round2/judging/render/octa_render.py; code/, builds.csv) and the grader stage, which labelled the same pictures by new rules: ${G}/ (rules_answer.md; code/make_sets.py, make_lumen_sets.py, rules.py, check_sets.py; sets/; its independent check ${G}/verify/verify_answer.md). The best simulated row so far, with no real label: OCTA-500 large vessels 0.874 to 0.880 Dice from the set g1lumen_units_inner (the large-vessel label CUT BY LUMEN from the truth), against 0.787 from the earlier simulator of Kreitner et al. 2024 and 0.909 from real labels.
- The harness of the test on real labels: ${E}/ (protocol.md; code/README.md; splits.json; code/ with datasets, experiments, train). The few-label test in its development form: ${E}/few_dev/ (addendum.md is the model for YOUR addendum: rules of reading fixed in writing before the first training, guards that refuse a test part, a queue that waits for other queues, records that carry the hash of the rules; code/fd_guards.py, fd_queue.py, fd_tables.py; log.md).
${NOTES}
RULES OF EVIDENCE
- No composite score. Each test by itself; a difference beside the spread between trainings of the same set.
- TEST PARTS STAY UNSEEN: Giarratano regions 31 to 55, the ROSE-1 test folders, OCTA-500 eyes 10451 to 10500 are not opened, read, listed or scored by anything here (name the images in every script, no wildcard over a real folder; take the guards of few_dev). You score on the VALIDATION parts alone (Giarratano 22 to 30; ROSE-1 training folder 26 to 30; OCTA-500 10441 to 10450). Say beside every number of ROSE-1 and Giarratano that their validation parts are not clean for this project's pictures (the renderer's numbers were fitted on all 30 scans of the ROSE-1 training folder; a stroke was fitted on Giarratano's regions 1 to 30): they are clean for THIS comparison, because the three sets share one renderer and one label rule.
- The ROSE data are restricted (${N}/octa/restricted/README.txt): numbers only; no ROSE image or per-pixel array outside ${N}/octa/restricted/; no network trained on ROSE is kept (you train on simulated pictures only, so none arises). Nothing of this experiment is published by you.
- The eyes: S's numbers were chosen on the eyes 6001 to 6008 and the slack of B* on the same: none of them may be in a set. Use eyes that no rule of a stage was shaped on, the same seeds for the three variants, and say which.
- A judgement of a picture is that of an AI vision model: say so. What a colleague found and nobody checked is passed on as unverified. The person who owns the project is 'the owner' and 'they'; an author of a paper is named, never called he or she.

TOOLS AND RULES
- Python for the engine and the beds: the wrappers of ${M}/bounded/build (py.sh and its kin; read them). Python for PyTorch: ${E}/venv/bin/python -I (the only environment with PyTorch).
- The machine has four cores and 15 GB of memory that many jobs share, and it was restarted once tonight. ONE TRAINING AT A TIME ON THE WHOLE MACHINE: the queue of the few-label test (${E}/few_dev, 196 short trainings) runs until about 04:30 UTC and has priority, and its verifier may train a little after it. Your queue starts no training while any other process has PyTorch loaded (few_dev/code/fd_queue.py shows how to wait), trains at nice 5 with one thread, and is resumable: a record that is there is not made again. Everything else (growing eyes, beds, pictures) at nice 15, one process at a time, under 2 GB, no parallel pools, and may run while the other queue trains. A stage that starts again reads its own log.md and continues.
- Disk is short (about 12 GB free for everything): a 3 mm network is 9 to 12 MB: delete a network when its pictures are made; a set is about 10 MB; keep your folder under 600 MB and say at the end what it holds.
- Write only under ${F}/ (your own sub-folder). Do not edit the harness, the sets of others, the engine copies, the specifications or the repository: copy what you need to change, and say what you changed.
- Keep a running log (log.md in your folder): every hypothesis, what you ran, what came out. Read the clock (date -u) for every time you write down. Notes from the coordinator arrive as ${F}/NOTE_FROM_THE_COORDINATOR_<time>.md: look when you start and about every half hour, and say in your log that you read them.
- Put nothing that identifies a person or this project into any web request.`

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    answer_path: { type: 'string' },
    addendum_path: { type: 'string' },
    addendum_hash: { type: 'string' },
    eyes: { type: 'string', description: 'which seeds, why none of them shaped a rule, how many per set' },
    sets: { type: 'array', items: { type: 'object', properties: { set: { type: 'string' }, variant: { type: 'string' }, test: { type: 'string' }, pictures: { type: 'integer' }, label: { type: 'string' }, label_fraction: { type: 'string' }, passes_harness_check: { type: 'boolean' } }, required: ['set', 'variant', 'test', 'pictures', 'label', 'label_fraction', 'passes_harness_check'] } },
    same_but_for_trees: { type: 'string', description: 'how it was shown that the three sets of a test differ in the trees and in nothing else' },
    pictures_measured: { type: 'array', items: { type: 'object', properties: { quantity: { type: 'string' }, real: { type: 'string' }, U: { type: 'string' }, S: { type: 'string' }, Bs: { type: 'string' } }, required: ['quantity', 'real', 'U', 'S', 'Bs'] } },
    rows: { type: 'array', items: { type: 'object', properties: { test: { type: 'string' }, score: { type: 'string' }, U: { type: 'string' }, S: { type: 'string' }, Bs: { type: 'string' }, S_minus_U: { type: 'string' }, Bs_minus_U: { type: 'string' }, reads: { type: 'string', enum: ['S better', 'S worse', 'B* better', 'B* worse', 'both better', 'both worse', 'mixed', 'nothing'] }, existing_set_for_reference: { type: 'string' } }, required: ['test', 'score', 'U', 'S', 'Bs', 'S_minus_U', 'Bs_minus_U', 'reads', 'existing_set_for_reference'] } },
    trainings: { type: 'string', description: 'how many, how long each, what waited for what' },
    reading: { type: 'string', description: 'what the tables say for the question, by the rule of the addendum, and what they cannot say' },
    my_reading_for_the_owner: { type: 'string' },
    changed_after_seeing_numbers: { type: 'array', items: { type: 'string' } },
    not_done: { type: 'array', items: { type: 'string' } },
    folder_mb: { type: 'number' },
  },
  required: ['answer_path', 'addendum_path', 'addendum_hash', 'eyes', 'sets', 'same_but_for_trees', 'pictures_measured', 'rows', 'trainings', 'reading', 'my_reading_for_the_owner', 'changed_after_seeing_numbers', 'not_done', 'folder_mb'],
}

phase('Build')
const built = await agent(
  `${CONTEXT}

YOUR TASK: find out whether the sunburst matters for pre-training. Build, for each of four tests, three training sets that differ in the trees of the eyes and in nothing else (U: the engine as it is; S: the studied closing stage, variants/S.json; B*: the bound with a slack of 0.3, variants/Bs.json), train the harness's network on each with no real label, and score on the real validation parts. Work in ${F}/build/.

1. THE RULES FIRST. Before any training write ${F}/build/addendum.md after the model of ${E}/few_dev/addendum.md and fix it (its SHA-256 into every record; a record made under another text is refused):
   - the tests, the scored images (the validation parts, all of each and nothing else) and the score of each: OCTA-500 3 mm, large vessels, Dice; Giarratano, every visible vessel, Dice; ROSE-1 superficial, Dice; ROSE-1 deep, cl-F1 within 3 px;
   - the sets: per test the recipe of the set that the few-label test starts from (g1lumen_units_inner for OCTA-500; g1_units_svc for Giarratano; g1s_units_svc for ROSE-1 superficial; g1_units_dvc for ROSE-1 deep: the same bed generator, renderer, device, form, label rule, number of pictures per eye and file layout as that set), made on the three kinds of trees; the eyes;
   - the trainings: the harness's own training of a simulated set, unchanged (the constants of the transfer rows), THREE training seeds per set; the threshold as the harness chooses it for a row without real labels, and a second reading with the threshold chosen on the real TRAINING part (few_dev's wider grid), because a threshold moves such rows by points;
   - the reading: for a test and a pair of variants the three per-seed differences read 'better' or 'worse' only if they have one sign, their mean is above their spread and not under a floor, in both readings; else 'nothing'. Floors, set now: 0.010 Dice, 0.030 cl-F1; take few_dev's larger floor where one of its starts needed one, and say why. Say how often such a cell passes by chance with three seeds;
   - what the experiment decides and what not: 'nothing' in all four tests means the trees are not what limits transfer today, NOT that the sunburst is right; a difference is a reason to look further, not a licence to change the engine;
   - one more row that needs no training and is fixed now: the pictures of the three sets beside the real training parts by the measures of ${M}/harness (bright lines and spokes on the circles, closed share at equal length), so that it is seen whether the sets differ in the picture at all.
2. THE EYES. As many eyes per set as the sets you copy have (24, four pictures each, unless their README says otherwise), none of 6001 to 6008, the same for the three variants. Grow each under U, S and B* with the patched copy; hold the U eyes against the pinned engine on a sample (digest); say how long an eye takes.
3. THE SETS. For each eye and variant the 3 mm network at the fovea by the bed generator that the copied sets used (if that is not the engine study's bed_proto, say which it is and why it runs on changed trees), the pictures by the renderer and form of the copied set, the labels by the rule of the copied set (for OCTA-500 the large vessels cut by lumen from the truth: the trees decide the label there, which is the point). Twelve sets (four tests, three variants; where two tests share pictures, share them). Each passes the harness's own check of a set (${G}/code/check_sets.py and the harness's). Show that the three sets of a test differ only by the trees: the same seeds of every random draw of the renderer and of the label rule, the same code by hash, the same capillary bed where the trees are the same (a field far from the fovea of one eye, or the U set built twice, byte for byte).
4. LOOK before you train: a sheet per test with the same eye under U, S and B* (picture and label), eight eyes, in ${F}/build/sheets/ (simulated only). Say what you see; an AI vision model's look.
5. THE TRAININGS. 36 trainings (12 sets, three seeds) in one resumable queue that waits for every other queue. Order: seed 0 of every set first, so that a first table exists early. Before the queue: a planted test of your own code (a set whose labels are shifted by 3 px must score worse; the U set copied under a second name must read 'nothing' against itself; the guards refuse a test part).
6. THE TABLES, written from the records by code: per test U, S, B* (mean and the three seeds), S minus U and B* minus U with the reading by the rule, both threshold readings, and for reference the row of the existing set of the same recipe (its trees are the engine's too: your U should lie near it; if it does not, find out why before you read anything). The picture measures beside them.
7. Write ${F}/build/answer.md: the question, what was built, the tables, what they say by the rule, what they cannot say, everything you changed after seeing a number, and your reading for the owner in plain words: does the experiment give a reason to change the engine near the macula for the sake of pre-training? Return the summary the schema asks for.`,
  { label: 'trees:build', phase: 'Build', schema: BUILD_SCHEMA },
)

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    stands: { type: 'array', items: { type: 'string' } },
    does_not_stand: { type: 'array', items: { type: 'string' } },
    faults: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['A', 'B', 'C'] }, fault: { type: 'string' }, evidence: { type: 'string' }, remedy: { type: 'string' } }, required: ['severity', 'fault', 'evidence', 'remedy'] } },
    rows_checked: { type: 'array', items: { type: 'object', properties: { test: { type: 'string' }, builder_reads: { type: 'string' }, checker_reads: { type: 'string' }, why: { type: 'string' } }, required: ['test', 'builder_reads', 'checker_reads', 'why'] } },
    verdict: { type: 'string', enum: ['the reading stands', 'the reading stands with limits', 'the reading does not stand'] },
    for_the_owner: { type: 'string' },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['report_path', 'stands', 'does_not_stand', 'faults', 'rows_checked', 'verdict', 'for_the_owner', 'not_checked'],
}

phase('Verify')
const verified = await agent(
  `${CONTEXT}

YOUR TASK: check, independently, an experiment that a colleague built: ${F}/build/ (addendum.md, answer.md, log.md, code/, sets, records, tables, sheets). Their own summary (nobody checked it): ${JSON.stringify(built)}
You did not build it; assume that it has faults and that its summary says more than its numbers bear. Work in ${F}/verify/ (copy what you run; change nothing of the colleague's).

1. THE RULES WERE FIXED FIRST: the addendum's hash in every record; the time of the addendum against the time of the first training in the logs; anything read or changed after a number was seen (the builder's list against the log).
2. THE GUARDS: no test part was opened, read, listed or scored (read the code for wildcards over real folders; run the guards against planted paths; the list of opened files of one scoring run); the scored images are exactly the validation parts.
3. THE SETS DIFFER IN THE TREES AND IN NOTHING ELSE: for three eyes of your choice grow U, S and B* yourself with the patched copy and build one picture and label of each test by the builder's code in a fresh process: the bytes of the builder's files; then by reading the code: every random draw of the renderer and of the label rule keyed alike in the three variants, no variant name in any branch but the trees. The U eyes against the pinned engine (digests of two eyes). No eye of 6001 to 6008 in a set.
4. THE NUMBERS: the tables again from the records by code of your own; three records scored again from their saved networks or, where none is saved, one training of one set and seed run again in the queue's manner (ONE training at a time on the machine: wait for every other queue) and held against its record; the reading of every cell by the addendum's rule, in both threshold readings; the chance that a cell passes by chance, as the addendum states it.
5. IS U WHAT THE EARLIER SETS WERE: the builder's U row beside the existing set of the same recipe; if they differ by more than the spread between seeds, why.
6. TRY TO BREAK THE READING: is a difference (or its absence) the trees', or the label's amount (the marked fraction of the three sets, the threshold the harness chose), or the number of pictures, or one eye of the validation part (the per-image scores: does one image carry a difference)? Would the reading change with the scores restricted to the ring of 0.6 to 1.4 mm about the fovea of a validation image, where the sunburst is (only where the validation images hold the fovea and their centre is known without opening a test part; say if it cannot be done)?
7. LOOK at the builder's sheets and at four eyes of your own: are the S and B* pictures different from U to the eye, and is any nearer what you know of real pictures? An AI vision model's look: say so.
Write ${F}/verify/report.md and return the summary the schema asks for: what stands, what does not, the faults by severity with evidence and remedy, each row's reading by you beside the builder's, and in plain words for the owner what the experiment says about changing the engine near the macula.`,
  { label: 'trees:verify', phase: 'Verify', schema: VERIFY_SCHEMA },
)

return { built, verified }
