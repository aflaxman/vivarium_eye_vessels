export const meta = {
  name: 'thin-twigs-in-the-picture',
  description: 'Every rendered slab shows far too many straight thin vessels running toward the fovea. Measure it on real and rendered pictures, try rules for what becomes of thin tree twigs in the three-dimensional network, let blind raters look, verify',
  phases: [
    { title: 'Experiment', detail: 'the tell in numbers; candidate rules as network transformations; renders, counts, flow' },
    { title: 'Panel', detail: 'two blind raters on single tiles: real, as specified, two candidate rules' },
    { title: 'Verify', detail: 'independent check of counts, flow and recommendation' },
  ],
}

const N = args.scratch
const D = N + '/octa/design'
const R = N + '/octa/research'
const R2 = N + '/octa/round2'
const E = N + '/octa/eval'
const W = N + '/octa/twigs'
const PIN = N + '/wt/engine_pin'
const PY = 'PYTHONPATH=' + PIN + '/src:' + D + '/kit SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /opt/vev/bin/python'

const CONTEXT = `THE PROJECT
A Python package simulates the blood vessels of the healthy human retina: for one eye (one seed) the arteriole tree and the venule tree in one plane, down to twigs of about 8 um (the node table of the eye). It is being extended with capillary beds in depth and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images with exact labels can pre-train machine-learning algorithms.

THE PROBLEM OF THIS TASK
Every rendered superficial slab, whatever the pattern of its capillary beds, shows far too many straight thin vessels running toward the fovea: spokes. Real slabs show a handful of wide vessels that end well outside the avascular zone and a bed between them. Look at ${R2}/fitted/sheets/slabs_6001.png (two real Triton scans beside one simulated eye) and at the sheets of ${R2}/lobules/sheets and ${R2}/sprouts/sheets. Three designers of the beds named it as a tell they could not touch, because it comes from the trees.
What is known (${D}/capillaries_spec.md, section 4, with its table; the verified research ${R}/plexuses_verified.md):
- In a 3 x 3 mm field about 25 arterioles and 23 venules of the node table cross the circle of 1.2 mm diameter about the fovea; histology counts about 9 pairs, OCTA about 7.
- The specification cuts the trees by flow at about 15 um of lumen: vessels above are "kept vessels", twigs below are "pathway vessels" of the bed. At that cut 14.4 and 14.0 kept vessels cross the circle (at 20 um: 9.0 and 8.9), and the twigs below the cut number 8.4 and 8.5 per mm2 where they leave a kept vessel, which is what histology counts as arterioles and venules of the second order (10.9 and 12.1 um; 9 to 11.6 and 10 to 11 per mm2). So the number of twigs is about right. But a pathway vessel "keeps its course, its lumen, its type": in a picture it is still a straight bright line of 8 to 15 um, about 0.2 mm long, where a real vessel of that order is hard to tell from a capillary.
- The node table of an eye must not change: everything validated on fundus images rests on it. The three-dimensional network of a field is a new structure and may treat thin twigs differently from the node table, if that is argued and if it stays a function of the tissue (the same in every field that contains a place, every random choice a hash of whole-number names of the tissue, bounded reach).
- The instrument's core chain draws a vessel brighter with its lumen: 5.5 to 6.5 um reads 0.44 of the plateau of wide vessels, 9 to 12 um 0.58, 16 to 24 um 0.80 (${D}/judging_instrument/spec_work/LOG.md, experiment E4).

MATERIAL
- Networks in the exchange format with a layer file: round 2 designs ${R2}/lobules, ${R2}/sprouts, ${R2}/fitted (design.md, proto/ with a README that says how to build a field for a seed, networks/ for seeds 6001 to 6008 at 3 mm), and round 1 "units" (${D}/units). All designs of one seed share the same trees.
- A renderer: ${R2}/judging/render/ is being built for the judging of round 2 (if its README.md and report.md exist when you need it, use it; otherwise the core chain script ${D}/judging_instrument/spec_work/scripts/e6_slab_rule_display.py). No motion lines.
- Real pictures: OCTAGON (Topcon Triton, healthy, 3 mm: angio3superf.tif), AROMA (Zeiss PLEX Elite, graded good), ${N}/octa/data/inventory_checked.md for the rest. ROSE-1 (restricted, ${N}/octa/restricted, read its README.txt): training folders only, numbers only, any picture with a ROSE image only under ${N}/octa/restricted/_sheets/twigs/.
- Measuring code for pictures: ${D}/judging_instrument/measure_code/ (measures.py with tests, realdata.py). A flow solver: ${D}/growth/proto/hemo.py with the boundary conditions of ${D}/capillaries_spec.md section 5.

RULES
- Test parts of the main test stay unseen: Giarratano regions 31 to 55, the ROSE-1 test folders and all of OCTA-500 shape nothing (${E}/splits.json).
- No composite score: each quantity by itself, real beside rendered, by one measurement applied to both; test a new measure on synthetic pictures whose answer you know.
- Python: ${PY} script.py (import interchange as ix). One process at a time, under 2 GB, resumable; the machine is shared with other jobs and busy.
- Write only under ${W}/ (and the restricted sheets folder above). Do not edit the design folders, the specifications or the repository. Keep a running log (log.md) of every hypothesis, what you ran and what came out.
- Put nothing that identifies a person or this project into any web request.`

const EXPERIMENT_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    the_tell_in_numbers: { type: 'array', items: { type: 'object', properties: { quantity: { type: 'string' }, real: { type: 'string' }, as_specified: { type: 'string' } }, required: ['quantity', 'real', 'as_specified'] } },
    rules: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, definition: { type: 'string' }, picture: { type: 'string', description: 'the measured quantities under this rule, beside real' }, flow: { type: 'string' }, labels_and_targets: { type: 'string' }, same_tissue_in_two_fields: { type: 'string' }, cost: { type: 'string' } }, required: ['name', 'definition', 'picture', 'flow', 'labels_and_targets', 'same_tissue_in_two_fields', 'cost'] } },
    recommendation: { type: 'string' },
    what_remains: { type: 'array', items: { type: 'string' } },
    tiles_dir: { type: 'string' },
    key_path: { type: 'string' },
    n_tiles: { type: 'integer' },
    how_to_apply: { type: 'string', description: 'the exact call that applies the recommended rule to a network in the exchange format' },
    sheets: { type: 'array', items: { type: 'string' } },
  },
  required: ['report_path', 'the_tell_in_numbers', 'rules', 'recommendation', 'what_remains', 'tiles_dir', 'key_path', 'n_tiles', 'how_to_apply', 'sheets'],
}

const RATING_SCHEMA = {
  type: 'object',
  properties: { ratings_path: { type: 'string' }, n_rated: { type: 'integer' }, what_decided: { type: 'array', items: { type: 'string' } } },
  required: ['ratings_path', 'n_rated', 'what_decided'],
}

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    counts_reproduced: { type: 'string' },
    panel: { type: 'string', description: 'scores by group and rater, from the key and the ratings, and what the raters named' },
    flow_and_targets: { type: 'string' },
    faults: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['the recommendation does not follow', 'wrong number', 'weak evidence', 'minor'] }, fault: { type: 'string' }, evidence: { type: 'string' }, remedy: { type: 'string' } }, required: ['severity', 'fault', 'evidence', 'remedy'] } },
    verdict: { type: 'string', description: 'which rule, if any, should be applied to the networks before the round 2 panels are made, and what the specification has to say' },
  },
  required: ['report_path', 'counts_reproduced', 'panel', 'flow_and_targets', 'faults', 'verdict'],
}

phase('Experiment')
const experiment = await agent(
  `${CONTEXT}

YOUR TASK: put the tell into numbers, try rules that remove it for a reason, and prepare a small blind panel.
1. The tell in numbers, by one code on real and rendered superficial slabs: find the centre of the avascular zone in the picture; on circles of 0.3, 0.45, 0.6, 0.8 and 1.0 mm radius about it count the vessels that stand out from the bed (by width and by brightness against the local bed; say exactly how, and test the counter on synthetic pictures), and for each its apparent width, how straight it is over 200 um and its angle to the radius. Real: OCTAGON healthy eyes and AROMA; ROSE-1 training pictures as numbers. Rendered: eyes 6001 to 6008 of two designs as they are. Also from the networks themselves: how many vessels by lumen class cross those circles, per eye, and how that spreads between eyes (the eyes of seeds 6001 to 6008 against the average-eye counts quoted above).
2. Rules. Each is a transformation of a network in the exchange format that leaves the node table of the eye alone and is a function of the tissue (hashes of whole-number names, bounded reach); write each as a function network -> network, and say exactly what it does:
   T0 as specified (twig keeps course and lumen);
   T1 lumen: a pathway twig tapers from its lumen where it leaves a kept vessel to a value near the capillaries' at its tip, or is capped at the second-order sizes of histology (10.9 and 12.1 um);
   T2 course: a pathway twig gets the fine waviness of the bed's capillaries (wavelength and amplitude measured on the design's own capillaries), ends fixed;
   T3 depth: a pathway twig leaves the superficial slab on its way to the bed it feeds as early as the layer model allows, where it feeds a deeper bed;
   T4 re-routing: the straight twig is taken out and its blood is carried by the chain of bed capillaries nearest to its course (the shortest way in the bed graph between its two ends, ties broken by a hash), which is widened to the twig's lumen;
   T5 the cut at 18 and at 20 um instead of 15, combined with the rules above;
   and what else the evidence suggests to you. Not every rule will be worth building; say which you dropped and why.
3. For each rule you keep: render eyes 6001 to 6004 of two designs (Triton 3 mm and AngioVue 3 mm superficial slabs), measure as in 1, and solve the flow of one network before and after (pressure along the twig, speed and flow in the bed it feeds, capillary speed median and spread): a rule that makes the picture right and starves the bed is no answer. Check that a rule keeps the same tissue the same in two fields (3 mm in 6 mm of eye 6001) and what it costs. Say what it does to the labels of large vessels, crossings and bifurcations, and to the targets of the specification's section 4 table.
4. Recommend one rule (or none), with the numbers, and say what remains of the tell and where it comes from then (the kept vessels themselves: 14 where 9 are counted).
5. A small blind panel, singles only: 8 real Triton superficial slabs from 8 healthy eyes; 8 tiles as specified (T0); 8 tiles under your recommended rule; 8 under your second-best. Every simulated tile is an eye of its own: seeds 6401 to 6424, built with the prototypes of two designs in alternation (the same designs for every rule), rendered with the same settings and different noise seeds, after the renderer's own loss of capillaries if it has one (the same for every tile). One format for all, no text, no border, nothing in a name or in a trivial statistic that tells the group (measure size, bit depth, file size, mean grey per group and equalise or report). Tiles to ${W}/tiles/ as tile_001.png and so on with a manifest.json that gives only file names; the key to ${W}/key/key.json (that directory holds nothing else).
Deliver ${W}/report.md with the table real beside each rule, sheets under ${W}/sheets/ (one eye, real beside each rule, with a zoom on the macula; no ROSE image), and the functions under ${W}/code/ with a README that says how to apply a rule to a network.`,
  { label: 'twigs:experiment', phase: 'Experiment', schema: EXPERIMENT_SCHEMA },
)

phase('Panel')
const ratings = await parallel([1, 2].map(i => () => agent(
  `You are a rater in a blind panel on medical images. You have experience looking at optical coherence tomography angiography (OCTA) of the human retina.
The directory ${W}/tiles/ holds en face OCTA images of the superficial slab of the central 3 x 3 mm of the retina, one per file. Some are real exports of a clinical instrument, some are simulated. You are not told how many of each. Read nothing outside that directory: no other file or folder may be opened, listed or searched, and do not look for a key.
Look at every image (open each file and view it). For each give: a score from 0 to 100 for how likely it is a real export; a score from 1 to 10 for how natural the larger vessels look (how many there are, how they run, how they end, how they branch into the bed); a score from 1 to 10 for how natural the capillary bed looks; and in a few words what decided it. Judge each image on its own; do not assume any share of real images.
Write ${W}/ratings/rater_${i}.json: a list of {"tile": file name, "p_real": 0-100, "vessels": 1-10, "bed": 1-10, "why": "..."} for every tile. Then list what gives simulated images away, most telling first, the larger vessels and the bed separately.`,
  { label: 'twigs:rater' + i, phase: 'Panel', schema: RATING_SCHEMA },
)))

phase('Verify')
const verified = await agent(
  `${CONTEXT}

YOUR TASK: verify an experiment and its recommendation before a rule is applied to every network of the round 2 judging. Write under ${W}/verify/.
A colleague measured the tell, tried rules and made a blind panel: ${W}/log.md (its closing section, from the heading '13:06 Closing' on, is the report: a file named report.md could not be written), ${W}/code/ (README.md), ${W}/tiles/, ${W}/key/key.json; two raters rated the tiles: ${W}/ratings/. The colleague's summary, for orientation only: ${JSON.stringify(experiment)}. What the raters returned: ${JSON.stringify(ratings)}
Assume there are faults.
1. The counts: write your own counter of vessels that stand out on a circle and apply it to ten real and ten rendered pictures per rule; do the colleague's counts hold, and do they depend on the threshold of "standing out"? Count on the networks themselves with your own code.
2. The panel: score it from the key and the ratings with your own code: p_real, the two sub-scores, by group and rater; what the raters named for each group; whether a trivial difference between groups exists that the colleague did not report. Two AI raters are weak evidence; say what the panel supports.
3. Flow and targets: apply the recommended rule to one network yourself and solve its flow before and after; is the bed fed as before? Does the rule keep the same tissue the same in two fields? Does it move a target of the specification (pathways per mm2, crossings among kept vessels, the labels of large vessels)?
4. Is the recommended rule argued from anatomy (what a vessel of that order is in a real retina) or only fitted to the picture? Is something simpler as good?
5. The diagnosis of the closing section F, on which a larger decision hangs: that what remains of the tell lies in the node table of the eye (about 28 vessels of 15 um and more cross the circle of 1.2 mm radius where a real picture shows about 15 that stand out and histology 9 pairs; they look 22 to 24 um wide where real ones look 24 to 28; those of 20 um and more are straighter than real ones). Count on the node tables of the eyes 6001 to 6008 with your own code, by lumen class and circle; hold the counts against the verified research (${N}/octa/research/plexuses_verified.md and what it cites on the number and calibre of arterioles and venules about the fovea) and against real pictures measured by your own counter. Then test the other explanation: that the trees are right and the instrument draws them wrong. How wide and how bright does the renderer draw a single straight lumen of 12, 15, 18, 20, 25, 30 and 40 um on a bed like a real one (synthetic networks of your own), by the colleague's measure of apparent width and brightness, and what do real pictures show for vessels of the same classes of apparent width (their brightness over the wide-vessel level, their number per circle)? Say which share of the excess is the trees' (number, calibre, course) and which the instrument's (width, brightness by calibre), and what evidence would be needed to be sure. Do not change the node table or the engine.
Deliver ${W}/verify/verify_answer.md (the harness refuses a subagent's file named report.md) and a verdict: which rule, if any, should be applied to the networks before the round 2 panels are made, how exactly, and what ${D}/capillaries_spec.md section 4 would have to say.`,
  { label: 'twigs:verify', phase: 'Verify', schema: VERIFY_SCHEMA },
)

return { experiment, ratings, verified }