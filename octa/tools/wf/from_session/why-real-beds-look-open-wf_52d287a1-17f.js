export const meta = {
  name: 'why-real-beds-look-open',
  description: 'Find out, by measurement on real pictures, by reading and by model experiments, why capillary beds look broken and open in real single OCTA frames and closed in every rendered one, and what the instrument chain has to do about it',
  phases: [
    { title: 'Evidence', detail: 'real pictures and tracings measured; the literature read and re-read' },
    { title: 'Model', detail: 'candidate mechanisms in the core chain, held against the evidence' },
    { title: 'Verify', detail: 'independent check of measures, experiments and conclusion' },
  ],
}

const N = args.scratch
const D = N + '/octa/design'
const R = N + '/octa/research'
const R2 = N + '/octa/round2'
const E = N + '/octa/eval'
const W = N + '/octa/continuity'
const PIN = N + '/wt/engine_pin'
const PY = 'PYTHONPATH=' + PIN + '/src:' + D + '/kit SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /opt/vev/bin/python'

const CONTEXT = `THE PROJECT
A Python package simulates the blood vessels of the healthy human retina and is being extended with capillary beds in depth and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images with exact labels can pre-train machine-learning algorithms. The aim of this stage is healthy eyes that are realistic enough for that use.

THE PROBLEM OF THIS TASK
Two blind panels told every rendered slab from real exports (real 81 to 94 of 100, rendered 4 to 10). The most telling reason, in every rater's words and in one rater's measurement: in rendered tiles 75 to 83 % of the dark ground lies in closed capillary cells, in real tiles 0.1 to 4 %; real pictures show a broken, dotted bed with free ends, not a closed mesh. On Giarratano's hand tracings of real superficial slabs a line ends freely 1.46 times per mm of traced vessel; a simulated network has no free end by rule (0.07). Real tracings show long, thin, nearly parallel rows with few visible cross-links; a drawing of every capillary of a simulated superficial slab with the tracer's pen is nearly white.
Nobody knows yet whether that is the instrument, the network, or both. What is known:
- The instrument specification (${D}/instrument_spec.md, under revision after an attack: ${D}/judging_instrument/spec_attack.md) has a core chain that was tested in small scripts (${D}/judging_instrument/spec_work/scripts/e3_core_chain.py and e6_slab_rule_display.py; log ${D}/judging_instrument/spec_work/LOG.md): 5 um depth cells, a beam of 8.6 um, the overlap law in the plane with constant 0.32, log-normal speckle per cell (CV 0.45) before the maximum over the cells of a slab, a display per device. It gives the real brightness of capillaries against wide vessels, the real beading (CV 0.16 to 0.18) and the real grain. Its pictures are still closed nets on a floor that is too clean. Its author tried a term for gaps between red cells (capillary voxels dimmed with a probability) and rejected it because the maximum over the cells of the slab filled the gaps; that was one form, tried quickly.
- With every capillary drawn the chain holds 17.8 to 20.9 mm of skeleton per mm2 in an AngioVue superficial slab; real sets hold 13.8 (ROSE-1, mixed disease) and 22.3 (Edinburgh regions); on Triton 22.5 against 15.7 real. With a flow response fed by speeds that are four to seven times too slow the amounts fit, which is a wrong reason.
- Verified reading (${R}/imaging_verified.md, ${R}/depth_flow_verified.md; read their tables before searching anew): averaging five frames lowers end points by 32 % and raises vessel length by 14 % against one frame (row 12 of the imaging table); red cells in parafoveal capillaries are about 20 um apart and fill 0.41 to 0.48 of capillary length (row 37); about 2 % of capillary-like tubes pass no red cell at all, a lower bound (row 39); the law by which red cells divide at a branch was tested on 60 human retinal junctions (Ding 2025), and the standard constant of the rat law would leave a branch without red cells below 11 % of the flow, the refitted one below 1 % (section b, point 6); brightness depends weakly on speed for normal capillaries and on how much of a voxel holds moving cells (point 7).
- Networks to work with: round 2 designs ${R2}/lobules and ${R2}/sprouts (design.md, proto/, networks/ for seeds 6001 to 6008 as 3 mm fields in the exchange format with a layer file; their beds are no honeycombs any more; flow is not solved in them), and round 1 "units" (${D}/units, flow solved). A flow solver: ${D}/growth/proto/hemo.py (and its port in the package branch at ${N}/wt/cap_wp2/src/vivarium_eye_vessels/retina/hemo.py); it solves pressures and flows with one haematocrit and does not divide red cells at branches.

CANDIDATE MECHANISMS (to be tested, not assumed; add your own)
a. Speckle, noise and display alone: a beaded line under a noise floor breaks into dots once a picture is cut at any threshold; the rater's closed-cell measure may be a measure of pixel-wide gaps.
b. Red cells in time: cells pass in single file with gaps; a voxel sampled twice 3 to 5 ms apart gives signal only where cells are; one acquisition is dotted, an average of several is continuous. Different devices repeat and merge differently.
c. Low red-cell flux in some segments: cross-links between parallel capillaries carry little flow, and red cells divide unevenly at branches; such segments are dim or dark as wholes, which leaves rows and no free ends.
d. Geometry: a capillary leaves the slab (to another bed) and so ends in a slab picture; cross-links run at another depth than the rows they join.
e. Resolution and sampling: parallel capillaries nearer than two or three pixels merge; a tracer draws one line for two.
f. The network holds too much: the bed of the nerve fibre layer of round 1 (kept by round 2) holds 34 mm per mm2 at 2 mm nasal where 21 is the target, and what the superficial slab should hold at 0.5 to 1.5 mm from the fovea was never set against in vivo counts.

RULES
- Test parts of the main test stay unseen by everything that shapes the simulator: Giarratano regions 1 to 30 are the development part, 31 to 55 the test part (${E}/splits.json); of ROSE-1 only the training folders; OCTA-500 not for fitting. OCTAGON (Topcon Triton, healthy, 3 and 6 mm scans of the same eyes), AROMA (Zeiss PLEX Elite, graded) and the other open sets of ${N}/octa/data/inventory_checked.md are in no test.
- The ROSE data under ${N}/octa/restricted are restricted (read its README.txt): numbers only; a picture that shows a ROSE image goes under ${N}/octa/restricted/_sheets/continuity/ and nowhere else.
- No composite score: each quantity by itself, real beside rendered, by one measurement applied to both. Test every new measure on synthetic pictures whose answer you know and keep the tests beside the code.
- Independent measuring code that exists: ${D}/judging_instrument/measure_code/ (measures.py with tests; realdata.py reads the real sets), the rater's closed-cell measurement in ${D}/judging_instrument/rater_logs/ and the raters' reasons in ${D}/judging_instrument/panel.md and ${D}/judging/panel.md.
- Python: ${PY} script.py (import interchange as ix). One process at a time, under 2 GB, resumable; four cores shared with other jobs (a training runs beside you).
- Write only under ${W}/<your part>/ (and the restricted sheets folder above). Keep a running log (log.md) of every hypothesis, what you ran and what came out.
- Put nothing that identifies a person or this project into any web request.`

const REAL_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    measures: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, definition: { type: 'string' }, tested_on: { type: 'string' } }, required: ['name', 'definition', 'tested_on'] } },
    table: { type: 'array', items: { type: 'object', properties: { quantity: { type: 'string' }, device_and_slab: { type: 'string' }, real: { type: 'string' }, core_chain_render: { type: 'string' }, reading: { type: 'string' } }, required: ['quantity', 'device_and_slab', 'real', 'core_chain_render', 'reading'] } },
    repeated_acquisitions: { type: 'string', description: 'what two acquisitions of the same tissue show: which share of capillary length is in one and not in the other, and of what kind' },
    what_the_evidence_says_about_each_mechanism: { type: 'array', items: { type: 'string' } },
    targets_for_a_model: { type: 'array', items: { type: 'string' }, description: 'numbers a model must reproduce, each with its definition and its spread between eyes' },
  },
  required: ['report_path', 'measures', 'table', 'repeated_acquisitions', 'what_the_evidence_says_about_each_mechanism', 'targets_for_a_model'],
}

const LIT_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    sources_path: { type: 'string', description: 'JSON list of every source opened: citation, DOI or PMID, what was read (abstract, full text), a summary of two or three sentences of what it shows for this question' },
    claims: { type: 'array', items: { type: 'object', properties: { claim: { type: 'string' }, number: { type: 'string' }, source: { type: 'string' }, read: { type: 'string', enum: ['full text', 'abstract', 'figure', 'secondary'] }, bears_on: { type: 'string' } }, required: ['claim', 'number', 'source', 'read', 'bears_on'] } },
    what_reading_says_about_each_mechanism: { type: 'array', items: { type: 'string' } },
    not_found: { type: 'array', items: { type: 'string' } },
  },
  required: ['report_path', 'sources_path', 'claims', 'what_reading_says_about_each_mechanism', 'not_found'],
}

const CHECK_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    confirmed: { type: 'integer' },
    corrected: { type: 'array', items: { type: 'object', properties: { claim: { type: 'string' }, was: { type: 'string' }, is: { type: 'string' }, source: { type: 'string' } }, required: ['claim', 'was', 'is', 'source'] } },
    not_checkable: { type: 'array', items: { type: 'string' } },
    conclusions_that_change: { type: 'array', items: { type: 'string' } },
  },
  required: ['report_path', 'confirmed', 'corrected', 'not_checkable', 'conclusions_that_change'],
}

const MODEL_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    experiments: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, hypothesis: { type: 'string' }, what_was_run: { type: 'string' }, result: { type: 'string' }, verdict: { type: 'string', enum: ['confirmed', 'refuted', 'partly', 'not decided'] } }, required: ['name', 'hypothesis', 'what_was_run', 'result', 'verdict'] } },
    table: { type: 'array', items: { type: 'object', properties: { quantity: { type: 'string' }, real: { type: 'string' }, chain_as_specified: { type: 'string' }, best_model: { type: 'string' }, verdict: { type: 'string', enum: ['meets', 'near', 'misses'] } }, required: ['quantity', 'real', 'chain_as_specified', 'best_model', 'verdict'] } },
    answer: { type: 'string', description: 'why real beds look open, in plain words, with the share each mechanism carries and what remains unexplained' },
    changes_to_the_instrument: { type: 'array', items: { type: 'string' }, description: 'each change to the chain of the instrument specification, exactly: formula, numbers, where in the chain, what it costs' },
    changes_to_the_network: { type: 'array', items: { type: 'string' }, description: 'what the network or its flow solution must carry or change' },
    sheets: { type: 'array', items: { type: 'string' } },
    limits: { type: 'array', items: { type: 'string' } },
  },
  required: ['report_path', 'experiments', 'table', 'answer', 'changes_to_the_instrument', 'changes_to_the_network', 'sheets', 'limits'],
}

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    measures_sound: { type: 'string' },
    numbers_reproduced: { type: 'string' },
    answer_follows: { type: 'string' },
    faults: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['the answer does not follow', 'wrong number', 'weak evidence', 'minor'] }, fault: { type: 'string' }, evidence: { type: 'string' }, remedy: { type: 'string' } }, required: ['severity', 'fault', 'evidence', 'remedy'] } },
    what_stands: { type: 'array', items: { type: 'string' } },
    what_does_not: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'measures_sound', 'numbers_reproduced', 'answer_follows', 'faults', 'what_stands', 'what_does_not', 'verdict'],
}

phase('Evidence')
const evidence = await parallel([
  () => agent(
    `${CONTEXT}

YOUR TASK: say in numbers what "broken and open" is in real single frames, device by device, and what the core chain's renders have instead. Write under ${W}/real/.
1. Measures that do not hang on one threshold. Start from the rater's closed-cell share and make it honest: how does it move with the threshold, with a one-pixel closing, with the noise of the floor? Add measures of the line itself (how long a capillary runs unbroken, at several cuts; the distribution of gaps along a ridge that a robust centre-line tracer follows through; free ends per mm), of the bed (cell areas and shapes where cells close; how parallel neighbouring capillaries are; the share of short cross-links against long rows), and of the floor between vessels. For each measure a test on synthetic pictures (lines with known gaps, known beading, known noise).
2. One tracer for real and rendered pictures alike, so that a "tracing" of a rendered picture can be set beside Giarratano's hand tracings: take the harness's tuned filter (${E}/code/filters.py; its parameters were searched on training images) or write a plain ridge tracer; show on regions 1 to 30 how far it is from the hand tracing (it will not be the same; say how it differs), then use the same tracer on both sides.
3. Real pictures: OCTAGON healthy eyes (Triton, 3 mm, superficial and deep), AROMA graded good (PLEX Elite), Giarratano regions 1 to 30 with their tracings (AngioVue superficial), ROSE-1 training pictures (numbers only). Rendered: the core chain as in e6_slab_rule_display.py on networks of lobules, sprouts and units, every capillary, same devices.
4. Two acquisitions of the same tissue: OCTAGON holds a 3 mm and a 6 mm scan of the same eye (the centre of the 6 mm scan is the 3 mm field at half the sampling); look in the inventory for any set with repeated or overlapping scans of one eye (mosaics, repeats, quality studies). Register a pair and measure which capillary length is seen in one and not in the other, where (beside wide vessels, near the zone, at random), and whether what is missing are whole segments or dots along a line. What is the same in two acquisitions is anatomy or steady flow; what differs is time, noise or sampling. Say what sampling alone does (resample the finer scan to the coarser).
5. Deliver ${W}/real/report.md: the table real beside rendered, per device and slab, with spreads between eyes; what the evidence says for and against each candidate mechanism; and a short list of targets a model must reproduce, each with its definition. Sheets with crops that show each finding (no ROSE image) under ${W}/real/sheets/.`,
    { label: 'evidence:real', phase: 'Evidence', schema: REAL_SCHEMA },
  ),
  () => agent(
    `${CONTEXT}

YOUR TASK: what is published about which capillaries a single OCTA acquisition shows and which it misses, and why. Write under ${W}/reading/.
Start from the verified notes (${R}/imaging_verified.md, ${R}/depth_flow_verified.md, ${R}/plexuses_verified.md and their source lists ${R}/*.sources.json): take what they already hold and search only for what they lack. Use the literature tools you have (PubMed search and full text where open; the web for publisher pages). Prefer papers with numbers; read the full text where you can and say when you had only the abstract.
Questions:
1. Single frame against averaged frames and against repeated scans: how do vessel length, end points, intercapillary areas, vessel density and "continuity" change with the number of frames, per device; which capillaries appear only after averaging (Uji 2017 and later, Schmidt 2019, Mo 2017 on radial peripapillary capillaries, others)? Repeatability of single capillaries between two scans.
2. OCTA against a reference that shows every capillary: matched histology (An 2018; Tan 2015; Balaratnasingam; Yu), fluorescein angiography with adaptive optics (Mo 2016), AO-OCT or AOSLO perfusion maps: which share of capillaries does a commercial OCTA show, which kind does it miss (calibre, depth, place, flow)?
3. The signal of one capillary: dependence on red-cell flux and haematocrit, not only on speed; plasma gaps; decorrelation against interscan time in people (variable interscan time analysis); whether signal drops out along a capillary in time; thresholds and noise removal that devices apply before export (split-spectrum amplitude decorrelation, OMAG, OCTARA: any published thresholding, masking by reflectance, or "projection-resolved" removal that deletes weak capillaries).
4. Red cells in a capillary network: the division of red cells at branches as measured in the human retina (Ding 2025) and what share of segments carries few or no cells; stalls; the spread of flux between neighbouring capillaries; thoroughfare channels and cross-links.
5. How dense a healthy superficial slab is in vivo at 0.5 to 1.5 mm from the fovea, by method (AOSLO, AO-OCTA, commercial OCTA skeleton density at 3 mm, histology), and how much of the nerve fibre layer's own capillaries lie there.
Deliver ${W}/reading/report.md (for each question what is known with numbers and sources, what is not; then what reading says for and against each candidate mechanism), ${W}/reading/claims.json (one row per claim with its number, source and how it was read) and ${W}/reading/sources.json (every source opened, with a two to three sentence summary, DOI or PMID).`,
    { label: 'evidence:reading', phase: 'Evidence', schema: LIT_SCHEMA },
  ).then(reading => agent(
    `${CONTEXT}

YOUR TASK: re-read a colleague's literature report before anything is built on it. Write under ${W}/reading_check/.
The report: ${W}/reading/report.md, claims.json, sources.json. The colleague's summary, for orientation only: ${JSON.stringify(reading)}
Open the sources yourself (literature tools, publisher pages). For every claim with a number that a model would be fitted to or a decision would rest on (take at least the thirty most consequential): is the number in the source, with that meaning, that unit, that population, that device and that region? Was a number taken from an abstract where the full text says otherwise? Is a "healthy" number from a mixed group? Is a derived number derived correctly? Then: which conclusions of the report change with your corrections, and is anything important missing that a search of an hour finds?
Deliver ${W}/reading_check/report.md and a corrected ${W}/reading_check/claims_checked.json (each claim: confirmed, corrected with the right value, or not checkable).`,
    { label: 'evidence:reading-check', phase: 'Evidence', schema: CHECK_SCHEMA },
  ).then(check => ({ reading, check }))),
])

const real = evidence[0]
const read = evidence[1]

phase('Model')
const model = await agent(
  `${CONTEXT}

YOUR TASK: find, by experiment in the core chain, what makes a rendered bed look as broken and open as a real one for the right reason, and say exactly what the instrument and the network have to change. Write under ${W}/model/.
Evidence from two colleagues:
- Real pictures measured (${W}/real/report.md; measures with tests in ${W}/real/): ${JSON.stringify(real)}
- Reading, re-read by an independent checker (${W}/reading/report.md, ${W}/reading_check/report.md and claims_checked.json; use the checked values): ${JSON.stringify(read)}
Work on a copy of the core chain (e6_slab_rule_display.py and the final text of the instrument specification's chapter 3, if it has been revised) and on networks of lobules, sprouts and round 1 units, four eyes each, AngioVue 3 mm and Triton 3 mm first, PLEX Elite if time allows. Use the colleague's measures as they are.
1. State each candidate mechanism as a model with numbers from the evidence, not tuned to the pictures where a published number exists:
   a. the chain as it is (speckle, noise, display), with the floor made as real as the specification describes;
   b. red cells in time: a train of cells per capillary with the published spacing and its spread, moved by the segment's speed between the repeats of the device, the signal of a voxel from the cells in it at the two times; the number of repeats and merged volumes of each device; averages of N acquisitions;
   c. flow by segment: solve each network (hemo.py, the boundary conditions of ${D}/capillaries_spec.md section 5), divide red cells at branches by the law as measured in human retina (and by the rat law, to see what the constant does), and let the signal of a segment follow its red-cell flux; report how many segments carry few or no cells and whether they are the cross-links;
   d. geometry: which share of free ends in a slab picture comes from capillaries that leave the slab, with the layer file of the network;
   e. resolution and sampling, by rendering at finer sampling and resampling;
   f. a superficial slab with less in it (the bed of the nerve fibre layer at its target, or absent where the layer is thin).
2. For each alone and for the combinations that the evidence allows: the colleague's table of targets, real beside rendered; the effect of averaging five frames against one (published: end points minus 32 %, length plus 14 %); what two acquisitions of one eye share and what they do not, as the colleague measured it on real pairs.
3. Decide which combination reproduces the targets for a reason that the evidence supports, what share each mechanism carries, and what remains unexplained. A fit by a mechanism that the evidence speaks against (speeds four times too slow; a loss without a cause) is not an answer.
4. Write the answer down as changes that can be built: for the instrument, formula by formula where it enters the chain (before or after the maximum, per repeat or per volume), every number with its source, the cost in time and memory, and what the labels have to follow (what "visible" means then); for the network, what its flow solution must carry (a column for red-cell flux or haematocrit per segment, a law for the division at branches) and what in the beds would have to change (cross-links, depth of cross-links, the nerve fibre layer).
5. Sheets: for one eye per design a real picture beside the chain as specified and the best model, superficial and deep, Triton and AngioVue geometry (no ROSE image); a sheet of tracings by the common tracer.
Deliver ${W}/model/report.md with every experiment as hypothesis, what was run, result, verdict.${args.resume_model ? '\n\n' + args.resume_model : ''}`,
  { label: 'model:mechanisms', phase: 'Model', schema: MODEL_SCHEMA },
)

phase('Verify')
const verified = await agent(
  `${CONTEXT}

YOUR TASK: verify an answer before the instrument is changed for it. Write under ${W}/verify/.
Colleagues measured real pictures (${W}/real/), read the literature (${W}/reading/, re-read in ${W}/reading_check/) and ran model experiments (${W}/model/report.md; if no file of that name exists, the report is ${W}/model/model_answer.md or the closing section of ${W}/model/log.md). The model's summary, for orientation only: ${JSON.stringify(model)}
Assume there are faults.
1. The measures: read the code and its tests; plant known gaps, beading and noise into synthetic pictures of your own and see that the measures return them; check that real and rendered pictures went through the same steps (resampling, grey scale, threshold) and that no test part of the main test was read.
2. Reproduce with code of your own at least: the closed-cell share and the free ends per mm on ten real and ten rendered pictures; the comparison of two acquisitions of one eye on three pairs (is the registration good enough to say that a capillary is missing rather than moved?); the effect of the best model on one network.
3. The answer: does each share of a mechanism follow from an experiment that isolates it? Is a number taken from the literature the checked one? Is the best model better on targets it was not tuned on (hold out one device or the averaging result)? Does it make anything worse that fitted before (capillary brightness against wide vessels, beading, widths: the table of experiment E3 in ${D}/judging_instrument/spec_work/LOG.md)?
4. The changes proposed for the instrument and the network: can they be built as written, what do they cost, do they keep a picture and its labels in step?
Deliver ${W}/verify/report.md: what stands, what does not, and a verdict.`,
  { label: 'verify:answer', phase: 'Verify', schema: VERIFY_SCHEMA },
)

return { real, reading: read, model, verified }