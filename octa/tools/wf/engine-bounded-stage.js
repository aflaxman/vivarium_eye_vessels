export const meta = {
  name: 'engine-bounded-stage',
  description: 'E28: a bounded variant of the growth engine\'s closing stage near the macula, built outside the package, shaped on eight eyes and judged once on twenty-two others by the tail; then two independent checks',
  phases: [
    { title: 'Build', detail: 'the bounded rule on a copy of the patched engine; development eyes, then the judging eyes once' },
    { title: 'Verify', detail: 'two independent checkers: counts and invariants; looking, fundus and OCTA scale' },
  ],
}

const N = args.scratch
const M = N + '/octa/macula'
const OUT = M + '/bounded'

const CONTEXT = `THE PROJECT
A Python package (repository /home/user/vivarium_eye_vessels; read its CLAUDE.md) simulates the development of the blood vessels of the healthy human retina: a growth engine (retina/plexus.py) grows one arteriole tree and one venule tree over tissue sites, a geometry module (retina/geometry.py) turns them into a node table of drawn vessels with lumens. The package is being extended with capillary beds, depth and a model of an OCT angiography (OCTA) instrument, so that simulated OCTA pictures with exact labels can pre-train machine-learning algorithms. The aim of this stage of the project: healthy eyes realistically enough for that use.

WHAT CAME BEFORE (read these; they are the basis of your work)
- The trees near the macula are a tell at OCTA scale: too many straight vessels of middle width aimed at the fovea (a sunburst). A study added three rules to a COPY of the engine, all off by default, and found a best variant: a closing stage in which only the channels round the fovea below 0.485 mm2 of flow (23.5 um, the thinnest vessel a fundus photograph shows) select their way again. The study: ${M}/engine/engine_answer.md (728 lines), with the copy of the package source (${M}/engine/src, from the pinned commit c632059), the patch (${M}/engine/variants/engine_study.patch), the variants as parameter files (${M}/engine/variants/*.json; the best one is ref40_f15_tm1_nt_hold), code, tables, sheets, log.
- An independent check of the study: ${M}/engine_verify/engine_verify.md (565 lines; code in ${M}/engine_verify/code, among it card_14.py, macula.py, faz_scan.py, voids.py, labels.py, strange.py, render_compare.py, check_invariants.py, grow_one.py; specs, work, sheets beside it). Its findings, which this experiment is about: with every new parameter at its default the patched engine grows the pinned engine's eyes to the last bit, and the stage does to the counts what it was built for. But switched on as studied it (1) puts a vessel of 40 um and more at the rim of the avascular zone in about a third of the eyes (14 eyes: nearest such row 1.35 -> 0.97 mm in the mean, least 0.69 -> 0.39 mm; within 0.6 mm in 0 -> 3 eyes; by the package's own anatomy card 1 -> 5 of 14 eyes more than two tolerances too near), because nothing bounds what a held trunk beside the zone may gather; (2) lets 7.4 % of the channels a photograph shows within 2.4 mm fall out of the node table and 28 % fall below photograph width, because the hold is on the parent and not on the flow; (3) turns the thin vessels round the fovea (rows under 15 um at 0.8 to 1.5 mm: 65 % of their length more than 60 degrees off the radius, unchanged 18 %), by the parameter refine_template = -1; (4) thins the drawn macula by 12 to 23 % between 0.8 and 2 mm; (5) costs label crossings (23 -> 9 in one eye; the capillary specification tolerates 10 to 28). Its section 8 lists the faults with the place in the patch, its section 9 what it would do.
- What the checker recommended and nobody built: "try the stage with the thin channels bound to the territory of the photographed vessel they hang on, so that every lumen a photograph shows stays and no trunk can grow at the zone, and with refine_template 0 beside -1; judge it on thirty eyes by the tail (the nearest vessel of 40 and of 60 um in each eye, not their means) and by looking."
- The decision so far, made by the coordinator and told to the owner of the project, who can overrule it: the growth engine of the package does not change now. Whether the stage goes into the engine at all (as an option that is off by default, so that no existing eye changes) depends on this experiment.

WHAT THIS EXPERIMENT IS
The bounded variant, built and judged OUTSIDE the package. Everything you write goes into ${OUT}/ (your own sub-folder of it where your task names one). Nothing of it goes into the repository, the package, or a document of the package; do not touch /home/user/vivarium_eye_vessels or any git worktree; do not change a file of the study or of its check (copy what you need).

THE EYES, fixed before anything is run
- Development eyes, on which the rule may be shaped and its free choices made: seeds 6001 to 6008 (the study's own eight).
- Judging eyes, on which nothing is shaped: seeds 2001 to 2012, 101 to 108, 0 and 7 (twenty-two eyes; 2001, 0 and 6008 are the eyes in which the check found the wide vessel at the zone, 101 to 108 are the seeds of the package's report). They are grown with the final rule and its final numbers ONCE; whatever is chosen after seeing them is said to be chosen after seeing them.
- All with the default parameters of the engine but for the variant's own. An eye of the default plexus takes about 22 s to grow and a second or two for the stage; the geometry some seconds more.

RULES OF EVIDENCE
- The tail, not the mean: for every quantity give the table per eye, the worst eye, and how many eyes pass a stated limit. A rule that is right in the mean and wrong in three eyes of twenty-two is wrong.
- "By construction" is a claim that is tested: if the rule is said to keep every lumen a photograph shows, count the channels of 0.485 mm2 and more of the unchanged eye, one by one, in the variant.
- Flow and lumen stay one rule: a channel carries the demand that hangs on it and has the lumen of that flow. No lumen is set by hand, nothing is hidden, cut or redrawn after the fact.
- No composite score. Real numbers beside the counts are quoted with their source as the study and its harness give them (${M}/harness/README.md, real_reference.json); numbers of the ROSE data sets may be quoted with their citation, no ROSE picture is opened by you, and no test part of a real label set is read (Giarratano regions 31 to 55, the ROSE-1 test folders, OCTA-500).
- Every judgement of a picture is that of an AI vision model: say so. Say plainly what was not done.
- When you pass on what someone found and nobody checked, say that it is unverified.
- The person who owns the project is "the owner" and "they"; never "he" or "she".

MACHINE
Four cores and 15 GB that many jobs share; a queue of network trainings has priority. Prefix every command that runs longer than a few seconds with nice -n 15; ONE process of yours at a time; keep it under 2 GB; load no PyTorch. Python: /opt/vev/bin/python with PYTHONPATH set to the src of YOUR copy of the engine (the interpreter imports the package of the main checkout otherwise: print vivarium_eye_vessels.__file__ once to be sure), SDL_VIDEODRIVER=dummy MPLBACKEND=Agg. Cache what is costly (a grown state per eye and variant) in your folder and delete caches of more than a few hundred MB when your tables are written: the disk has little room (keep your folder under 600 MB at any time and under 100 MB at the end).
Read the clock (date -u) in the same step as any time you write down. Keep a running log (log.md in your folder): what you ran, what came out, what you decided and why. Look for files named NOTE_FROM_THE_COORDINATOR_*.md in ${OUT}/ at the start and about every twenty minutes: they are newer than this text, and where they differ, they hold.`

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    answer_file: { type: 'string' },
    patch_file: { type: 'string', description: 'the patch of the bounded rule against the pinned source, and against the study\'s patched copy' },
    the_rule: { type: 'string', description: 'the bounded rule in plain words: what a thin channel may do, what "territory" is, every free choice with its value and on which eyes it was made' },
    variants: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, parameters: { type: 'string' }, what: { type: 'string' } }, required: ['name', 'parameters', 'what'] } },
    off_is_the_same_eye: { type: 'string' },
    invariants: { type: 'string' },
    tail_table: { type: 'string', description: 'per variant on the 22 judging eyes: nearest row of 40 um and of 60 um (worst eye, eyes within 0.6 and 0.85 mm), widest row within 0.8 mm, the anatomy card\'s count of eyes more than two tolerances too near' },
    held_vessels: { type: 'string' },
    thin_directions: { type: 'string' },
    density: { type: 'string' },
    gains: { type: 'string', description: 'what the stage was built for, per variant: supplying vessels of 20 um and more into the 3 mm field, side branches per mm, rows across the circles, straight rows aimed at the fovea' },
    fundus_scale: { type: 'string' },
    labels_and_octa_scale: { type: 'string' },
    looked: { type: 'string', description: 'what the sheets show, eye by eye where something is strange; an AI model\'s reading' },
    recommendation: { type: 'string', description: 'which variant, if any, is fit to go into the engine as an option that is off by default; with which numbers; and what it still does wrong' },
    chosen_after_seeing_judging_eyes: { type: 'array', items: { type: 'string' } },
    not_done: { type: 'array', items: { type: 'string' } },
    files: { type: 'array', items: { type: 'string' } },
  },
  required: ['answer_file', 'patch_file', 'the_rule', 'variants', 'off_is_the_same_eye', 'invariants', 'tail_table', 'held_vessels', 'thin_directions', 'density', 'gains', 'fundus_scale', 'labels_and_octa_scale', 'looked', 'recommendation', 'chosen_after_seeing_judging_eyes', 'not_done', 'files'],
}

phase('Build')
const built = await agent(
  `${CONTEXT}

YOUR TASK: build the bounded variant and judge it. Your folder: ${OUT}/build/ (make ${OUT}/ if it is not there).

1. Read the study (sections 0, 2.2 and the description of the stage, the patch itself: ${M}/engine/variants/engine_study.patch) and the check (sections 0, 3, 4, 8, 9). Copy the study's patched source into your folder (${M}/engine/src with the patch applied is what the study ran; the check's ${M}/engine_verify/src is the same thing made again from the patch) and show first that your copy at its defaults grows the pinned engine's eyes to the last bit (${N}/wt/engine_pin/src is the pinned source; three eyes are enough here, state and node table) and that the studied best variant in your copy gives the study's counts on one of its eyes.

2. Write the bounded rule into your copy as a further option of the closing stage (off by default; with it off the copy is what it was). The idea: a channel that a photograph shows (0.485 mm2 of flow and more in the eye as development leaves it) keeps its parent AND its flow, so its lumen; a thin channel may select its way again only among ways that end on the photographed channel it hangs on now, so that the blood a photographed channel carries is the blood it carried. Work out what that means in the engine's own terms (which sites belong to the territory of which held channel; what a thin channel inside a territory may choose; whether flow through a held channel is then unchanged exactly or within a bound; what happens to thin channels that hang on no photographed channel within the reach, for example directly on a trunk beside the zone; whether the stage still converges and in how many rounds). Where the idea leaves a choice, make it on the development eyes (6001 to 6008) and write down the choice, the alternatives tried and their numbers. If the idea cannot be built as stated, build the nearest rule that keeps every photographed lumen and say exactly how it differs.

3. The variants to run on every eye (development eyes first; the judging eyes once, at the end, with the final rule):
   U   the unchanged engine;
   S   the studied best variant (ref40_f15_tm1_nt_hold) as it is;
   B-  the bounded rule with refine_template = -1 and otherwise the best variant's numbers;
   B0  the bounded rule with refine_template = 0;
   S0  the studied stage unbounded with refine_template = 0 (it separates the two changes; the check says it was never run).
   If the development eyes show that another number of the stage should move with the bound (the reach of 2.4 mm, the rounds, the fine law), you may add ONE further variant B* with your numbers, fixed before the judging eyes are grown.

4. Measure, per eye and variant, with the check's code where it measures the thing (copy it; say where you changed it), else with code of your own that you test on a case with a known answer:
   a. the invariants of the package (each system one tree with one root, no vessel crosses a vessel of its own type, no vessel wider than its parent, the radius a function of flow and type alone), and that the eye is the same in two processes;
   b. THE TAIL: the distance from the fovea of the nearest row of 40 um and more, and of 60 um and more; the widest row within 0.8 mm; whether a row of 40 um and more lies within 0.6 mm and within 0.85 mm; the quantity of the package's anatomy card for vessels over 40 um with its tolerance (vnv.anatomy.anatomy_card on the node table, as card_14.py does), and how many eyes are more than two tolerances too near;
   c. the held vessels: of the channels of 0.485 mm2 and more within 2.4 mm in U, how many keep parent, how many keep their flow to within 1 % and to within 10 %, how many fall below 0.485 mm2, how many below 0.07 mm2 (no row of the node table any more), and how many channels become photograph-wide that were not;
   d. the direction of thin rows: of the length of rows under 15 um between 0.8 and 1.5 mm, the share within 30 degrees of the radius and the share more than 60 degrees off it;
   e. the drawn macula: drawn length per area between 0.8 and 1.5 mm and between 1.5 and 2 mm, and the share of tissue farther than 150 um from any drawn vessel;
   f. what the stage was built for (the study's section 0, item 3, and its code): vessels of 20 um and more into the 3 mm field (described: 14 to 18), side branches per mm, rows across the circles of 0.8, 1.0 and 1.2 mm (all, and of 15 um and more), straight rows aimed at the fovea on the 1.2 mm circle, how crooked thin rows are;
   g. where rows of the node table move beyond 2.4 mm and beyond 4 mm, and by how much;
   h. label crossings: the artery-vein crossings among rows of 15 um and more in the 3 mm field (the capillary specification tolerates 10 to 28), and the kept length at that cut.
   Then, for U, S and the one or two bounded variants that come out best: i. the package's report on the seeds 101 to 108 (python -m vivarium_eye_vessels.vnv.report with a model specification per variant, as the check ran it: its specs folder shows how; the anatomy scorecard and the image statistics, with every quantity that moves by more than half a tolerance); j. at OCTA scale, if an hour is left: the harness's quick table on two development eyes and two judging eyes (${M}/harness/README.md; the bed generator's copy is ${M}/engine/bed_proto), bright lines and spokes on the outer circles, closed share.

5. Sheets to look at (${OUT}/build/sheets/, PNG, a person will see some of them: titles that say eye, variant and scale; no real picture in them): for each of at least eight eyes, among them the three eyes with the worst tail under S and the three with the worst tail under your best bounded variant, a row of panels U | S | B- | B0 of the node table within 1.5 mm and within 3 mm of the fovea, lumens drawn to scale, arteries and veins in two colours, the planned avascular zone outlined, rows of 40 um and more marked; and one sheet of the whole posterior pole for two eyes. LOOK at every sheet yourself and write what you see, eye by eye where something is strange (rails along the zone, rings, combs, braids of artery and vein, bare patches, anything a person would call wrong).

6. Write ${OUT}/build/bounded_answer.md: the rule in plain words; every table (per eye, with the worst eye and the count of eyes beyond each limit; development and judging eyes apart); what the bound gains and what it costs against S and against U; whether any variant is fit to go into the engine as an option that is off by default, with which numbers, and what it still does wrong; what was chosen after seeing the judging eyes; what was not done. Beside it the patch of your rule (against the pinned source, and against the study's patched copy), the parameter files of your variants and the per-eye results as JSON. Return the summary the schema asks for.`,
  { label: 'bounded:build', phase: 'Build', schema: BUILD_SCHEMA },
)

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    answer_file: { type: 'string' },
    stands: { type: 'array', items: { type: 'string' } },
    does_not_stand: { type: 'array', items: { type: 'string' } },
    faults: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['A', 'B', 'C'] }, fault: { type: 'string' }, evidence: { type: 'string' }, remedy: { type: 'string' } }, required: ['severity', 'fault', 'evidence', 'remedy'] } },
    verdict: { type: 'string', enum: ['fit to go into the engine as an option that is off by default', 'fit with changes', 'not fit'] },
    reasons: { type: 'string' },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['answer_file', 'stands', 'does_not_stand', 'faults', 'verdict', 'reasons', 'not_checked'],
}

phase('Verify')
const VERIFY_HEAD = `${CONTEXT}

A colleague built the bounded variant and judged it. What they report (their own summary; nobody checked it): ${JSON.stringify(built)}

You are an independent checker. You did not build it; assume that it has faults and that its answer says more than its numbers bear. Do not change a file of the colleague (work on copies in your own folder). For every finding give the evidence (what you ran, where its output lies) and a remedy.`

const checks = await parallel([
  () => agent(
    `${VERIFY_HEAD}
Your folder: ${OUT}/verify_counts/. Your side: the rule, the counts and the invariants.
1. Read the patch of the bounded rule line by line against the answer's description of it: does the code do what the words say? What bounds the flow of a held channel, exactly? Is there a path by which a photographed channel loses or gathers blood all the same (thin channels that hang on a trunk directly, channels at the border of the reach, the order of the rounds, ties)? With the option off, is the copy the study's copy to the last bit (three eyes), and at all defaults the pinned engine (three eyes)?
2. Compute again, with code of your own (not the colleague's and not the earlier check's, though you may hold yours against theirs on one eye), on ten of the twenty-two judging eyes that you choose, and on SIX eyes that nobody has used (seeds 3001 to 3006): the tail (nearest row of 40 and of 60 um, widest row within 0.8 mm, rows of 40 um within 0.6 and 0.85 mm, the anatomy card's count), the held vessels channel by channel (parent, flow within 1 % and 10 %, fallen below 0.485 and below 0.07 mm2, newly photograph-wide), the direction of thin rows, the drawn length per area and the bare tissue, and three of the quantities the stage was built for. Where your number is not the colleague's, find out why.
3. The invariants of the package on all of these eyes, with a checker of your own for at least "no vessel crosses a vessel of its own type" and "no vessel wider than its parent"; the same eye in two processes with different PYTHONHASHSEED.
4. The fresh eyes are the test of the tail: say for each bounded variant how many of your six have a row of 40 um and more within 0.6 mm and within 0.85 mm, beside U and S, and name the worst eye.
5. Was anything shaped on the judging eyes that the answer does not own up to (the log's times against the files' times)?
Write ${OUT}/verify_counts/verify_counts.md and return the summary.`,
    { label: 'bounded:verify-counts', phase: 'Verify', schema: VERIFY_SCHEMA },
  ),
  () => agent(
    `${VERIFY_HEAD}
Your folder: ${OUT}/verify_look/. Your side: what an eye looks like, and what the variant costs at fundus and at OCTA scale.
1. LOOK. Draw sheets of your own (do not reuse the colleague's code for drawing; the node tables you may take from their cache where a spot check of two eyes shows that the cache is what the code grows) for twelve eyes: six judging eyes of your choice and the six fresh seeds 3001 to 3006, each as U | S | the bounded variants, within 1.5 mm, within 3 mm and over the posterior pole. Look at every panel and write, eye by eye, what a person would call strange: a wide vessel at the rim of the avascular zone, rails along it, rings and combs of thin vessels, a braid of an artery with a vein, bare patches, a macula that looks emptier, twigs at right angles to their trunks, anything else. Then count what you saw, so that a look becomes a number (as the earlier check did for the wide vessel at the zone). Your reading is an AI vision model's: say so.
2. Fundus scale: run the package's report on the seeds 101 to 108 for U and for the bounded variant that the colleague recommends (if they did, compare with theirs; if not, do it), and draw four eyes as the labeller's masks through vnv.observation for U and that variant: every quantity of the anatomy scorecard and every image statistic that moves by more than half a tolerance; how much of a drawing changes beyond 2.4 mm and beyond 4 mm, held against how much two labellers' hands differ where the study or its check gives that number.
3. OCTA scale, as far as an hour allows: on two fresh or judging eyes, the capillary network of a 3 mm field at the fovea built with the bed generator's copy (${M}/engine/bed_proto; the harness ${M}/harness and the earlier check's octa_eye.py and octa_field.py show how) on U and on the recommended variant, and the harness's quick table: bright lines and spokes on the circles of 0.8, 1.0 and 1.2 mm against the real numbers it holds, the closed share, label crossings and kept length at the 15 um cut. No instrument rendering is needed beyond what the harness does itself.
4. The claim that matters to the owner: does a bounded eye look more like a real macula than an unchanged one, at either scale, by anything you can show? Say what is shown, what is only counted, and what nobody has shown.
Write ${OUT}/verify_look/verify_look.md, with your sheets in ${OUT}/verify_look/sheets/ (no real picture in a sheet), and return the summary.`,
    { label: 'bounded:verify-look', phase: 'Verify', schema: VERIFY_SCHEMA },
  ),
])

return { built, checks }
