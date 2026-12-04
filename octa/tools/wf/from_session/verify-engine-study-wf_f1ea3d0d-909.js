export const meta = {
  name: 'verify-engine-study',
  description: 'Independent check of the study that proposes a closing stage of the growth engine for the thin vessels near the macula, before the owner is asked to decide',
  phases: [
    { title: 'Verify', detail: 'the patch applied afresh; eyes unchanged when off; invariants, counts, fundus report and drawings when on; the recommendation attacked' },
  ],
}

const N = args.scratch
const E = N + '/octa/macula/engine'
const V = N + '/octa/macula/engine_verify'
const PIN = N + '/wt/engine_pin'
const REPO = '/home/user/vivarium_eye_vessels'

const SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    patch: { type: 'string', description: 'does the patch apply to the pinned plexus.py and give the study\'s file; what it adds, in plain words' },
    off_is_the_same_eye: { type: 'string', description: 'which eyes, compared how (state arrays and node table, bit for bit), the pinned eyes of the test file, the result' },
    claims: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          claim: { type: 'string' },
          theirs: { type: 'string' },
          mine: { type: 'string' },
          how: { type: 'string' },
          verdict: { type: 'string', enum: ['stands', 'stands with a limit', 'does not stand', 'could not be checked'] },
        },
        required: ['claim', 'theirs', 'mine', 'how', 'verdict'],
      },
    },
    invariants_with_the_stage_on: { type: 'array', items: { type: 'object', properties: { invariant: { type: 'string' }, result: { type: 'string' }, holds: { type: 'boolean' } }, required: ['invariant', 'result', 'holds'] } },
    what_the_drawings_show: { type: 'string', description: 'what you saw on drawings of the best variant beside the unchanged eye, at the macula and at fundus scale, eye by eye; say that an AI vision model looked' },
    faults_found: { type: 'array', items: { type: 'string' }, description: 'most serious first, each with the eye, the number and where in the patch it comes from' },
    cost_of_way_a: { type: 'array', items: { type: 'string' }, description: 'everything in the package that has to change even if the stage is off by default: counts in documents and tests, generated configuration, anything that enumerates parameters' },
    cost_of_way_b: { type: 'array', items: { type: 'string' } },
    for_the_owner: { type: 'string', description: 'the decision in plain words: what each choice gains and costs, what is shown and what is not, and your own recommendation with its reasons' },
    sheets: { type: 'array', items: { type: 'string' } },
    not_done: { type: 'array', items: { type: 'string' } },
  },
  required: ['report_path', 'patch', 'off_is_the_same_eye', 'claims', 'invariants_with_the_stage_on', 'what_the_drawings_show', 'faults_found', 'cost_of_way_a', 'cost_of_way_b', 'for_the_owner', 'sheets', 'not_done'],
}

phase('Verify')
const verified = await agent(
  `THE SITUATION
The Python package vivarium_eye_vessels (repository ${REPO}; its CLAUDE.md describes it; read docs/model.md sections on the growth engine and docs/validation.md sections 3.4, 3.5, 4.8 and 5) simulates the development of the blood vessels of the retina. Its growth engine (src/vivarium_eye_vessels/retina/plexus.py) was judged at fundus scale by four blind panels, and tests pin two eyes to the last digit. The package is being extended with capillaries and a model of OCT angiography (OCTA). At OCTA scale the trees near the macula give simulated pictures away: too many thin, straight vessels aimed at the fovea (a "sunburst"), too few side branches.

A colleague studied, in a COPY of the engine, what could be changed: ${E}/ (engine_answer.md is the answer; log.md the record; variants/engine_study.patch the change to plexus.py; code/ the scripts; work/ the scans, reports and trees; sheets/ three drawings). The colleague's verdict: do not change the rules by which an eye develops; add a CLOSING STAGE after development in which only channels within 2.4 mm of the fovea that carry less than 0.485 mm2 (thinner than 23.5 um, the thinnest vessel a fundus photograph shows) select their way again, while every channel that carries 0.485 mm2 when the stage begins is held on its course (the variant "ref40_f15_tm1_nt_hold"). Claimed: with every new parameter at its default the engine grows the same eyes to the last bit; with the stage on, supplying vessels of 20 um and more into a 3 mm field 23.4 -> 17.8 (14 to 18 are described), side branches 2.86 -> 5.02 per mm, rows across the circle of 1.2 mm radius 48.0 -> 28.5, straight rows aimed at the fovea 14.9 -> 7.1; the fundus scorecard on seeds 101 to 108 33 / 13 / 3 of 49 quantities within one / one to two / beyond two tolerances (unchanged engine 32 / 13 / 4) and no image statistic with its mean outside the real range; every held channel keeps its parent (9,307 of 9,307 in two eyes) but not its lumen (a quarter of them within 2.4 mm fall below 0.485 mm2), so 46 % of the vessel pixels of a fundus drawing within 1.5 mm of the fovea change; nothing changes beyond 4 mm. Recommended: way A, the stage in the engine switched OFF by default (the package's eyes stay the judged ones; the OCTA pipeline switches it on), and a decision about making it the default only after more evidence. The colleague says plainly: nobody checked this, and nobody looked at a drawing of the best variant.

The owner of the package has to decide whether the engine may get this stage. Your check is what the owner will decide on.

YOUR TASK: check the study independently and try to refute it. Work under ${V}/ only (make it). Do not edit ${E}/, ${REPO}, any worktree under ${N}/wt/, or any other folder. Do not trust the study's scripts for anything you conclude: write your own code for the comparisons and counts (you may read theirs to learn definitions, and you may use the measuring harness ${N}/octa/macula/harness/ (README.md) and the package's own validation commands as instruments).

1. The patch. Copy ${PIN}/src (the pinned engine: the package at commit c632059) into ${V}/src and apply ${E}/variants/engine_study.patch to its plexus.py. Does it apply cleanly; is the result the study's copy (${E}/src); what does it add (parameters, functions, where the stage is called)? Read the new code closely: a generator with state, an order of handling that could change a result, anything that reads beyond its stated reach, anything that could act when the stage is off.
2. Off is the same eye. With every new parameter at its default: grow at least eight eyes with the patched copy and with the pinned engine (seeds 11 on the coarse plexus and with the defaults as tests/test_retina_engine.py pins them, 103, 2001, 6001, 6003 and four of your choice, among them the smallest and the largest avascular zone you find among twenty seeds by plexus.eye_anatomy or the state's anat) and compare every array of the state and the node table bit for bit. Run the pinned repository's own tests of the engine (the test file of commit c632059 in ${PIN}/tests) against the patched copy and say what passes; the two tests that count the parameters or enumerate them will fail or not: say which and why (that is part of the cost of way A).
3. On: the invariants of the package, with the stage on (the parameters of the best variant are in ${E}/variants/): each system is one tree with one root; flow of a channel equals the demand that hangs on it; no vessel crosses a vessel of its own type; no vessel is wider than its parent; within an eye the radius is a function of flow and type alone; no venous vessel in the plexus edge of an arterial one (state["shared_edges_left"]); the same eye from two fresh processes with different PYTHONHASHSEED; held channels keep their parent (count them yourself); sites beyond the stated reach keep parent, flow and lumen (find the farthest site that changes, in mm from the fovea). On twelve eyes at least, the eight above among them.
4. The counts near the macula, with your own code, on the eyes 6001 to 6008, unchanged and best variant: vessels of 20 um and more entering the 3 mm field, side branches per mm of a supplying arteriole, rows across circles of 0.6 / 0.8 / 1.0 / 1.2 mm by lumen class, straight rows aimed at the fovea, length of vessel of 20 um and more that runs round the fovea within 0.8 mm and at 0.8 to 1.5 mm, the nearest approach of vessels of 25 and 30 um to the fovea. Hold yours against theirs. Say what the SD between eyes makes of each difference.
5. Fundus scale. Run the package's report (python -m vivarium_eye_vessels.vnv.report with a model specification that sets the stage's parameters, through the patched copy by PYTHONPATH; one process at nice 15; about a quarter of an hour for eight seeds on this machine) for the unchanged engine and the best variant on seeds 101 to 108, and compare with the study's numbers. Then compare fundus drawings of four eyes pixel by pixel with your own measure, by distance from the fovea.
6. LOOK. Nobody has looked at the best variant. Draw the node tables of six eyes, unchanged beside best variant: the macula (3 mm), the posterior pole (12 mm), and fundus drawings as the observation model renders them (vnv.observation.render in the frame of one HRF photograph) for four eyes. Look at every sheet yourself and write down what you see, eye by eye: wide vessels that run round the fovea or along the zone, veins and arteries that follow each other where they did not, a seam where the stage's reach ends (1.5 to 2.4 mm), vessels that end blind or double back, anything a person would call strange. You are an AI vision model: say so; it is weak evidence, but it is the first look anyone has had.
7. OCTA scale, if time allows after 1 to 6: the harness in quick mode on two eyes the study did not use, unchanged and best variant (rows at equal length of line and counts on circles only; do not judge by how bright a thin vessel looks: the instrument is being fitted again).
8. The recommendation. List everything in the package that would have to change for way A (stage in the engine, off by default): the count of parameters in documents and tests (CLAUDE.md says PARAMS holds 124), configuration defaults generated from PARAMS (components/vasculature.py, model_spec.yaml), tests that enumerate parameters, documents; and whether "off by default" is truly free of risk for the judged eyes (the code path taken when off: is it the old code or new code with neutral numbers? Bit-identity on a handful of eyes is evidence, not proof: read the patch for where floating-point order could differ). For way B (on by default) list what the study lists and what it left out. Then say, for the owner, in plain words: what each choice gains and costs, what is shown and what is not, and what you would do.

RULES
- The machine has four cores and 15 GB shared by many jobs; network trainings of another experiment have priority. One process at a time, always at nice -n 15, one thread (OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1), nothing that loads PyTorch, any process under about 2 GB. Growing an eye takes 10 to 25 s here. Queues resumable: a cut run continues from your log.
- Python: /opt/vev/bin/python with PYTHONPATH=${V}/src (your patched copy) or ${PIN}/src (the pinned engine); SDL_VIDEODRIVER=dummy MPLBACKEND=Agg.
- Disk is short (about 11 GB free for everything): delete states and node tables when they are measured; say how much your folder holds at the end.
- No composite score: each quantity by itself. No number is tuned by you. When you pass on something of the study that you did not check, say so.
- Keep a running log (${V}/log.md): every hypothesis, what you ran, what came out; read the clock (date -u) for every time you write down.
- Evidence that arrives after this task was written is put into ${V}/ as files named NOTE_FROM_THE_COORDINATOR_<time>.md: look for them when you start and about every hour.
- Put nothing that identifies a person or this project into any web request; you should need none.

Deliver ${V}/engine_verify.md (the report) and return the structured result.`,
  { label: 'engine:verify', phase: 'Verify', schema: SCHEMA },
)

return { verified }
