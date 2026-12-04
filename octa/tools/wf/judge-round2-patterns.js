export const meta = {
  name: 'judge-round2-patterns',
  description: 'Judge the round 2 capillary patterns: one renderer on the core chain of the instrument specification, independent anatomy and rule checks, matched measurements, blind panels with one eye per tile, a small pre-training test, then a reasoned choice that is attacked',
  phases: [
    { title: 'Renderer', detail: 'one renderer for every design, checked against the instrument experiments' },
    { title: 'Judge', detail: 'anatomy and rules; matched measurements; tiles for the panels; training sets' },
    { title: 'Panel', detail: 'blind raters: real against simulated tiles, tracings, pairs of designs' },
    { title: 'Transfer', detail: 'networks trained on each design alone, scored on real development parts' },
    { title: 'Choice', detail: 'the pattern chosen from the evidence, attacked, final' },
  ],
}

const N = args.scratch
const D = N + '/octa/design'
const R2 = N + '/octa/round2'
const J = R2 + '/judging'
const E = N + '/octa/eval'
const PIN = N + '/wt/engine_pin'
const PY = 'PYTHONPATH=' + PIN + '/src:' + D + '/kit SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /opt/vev/bin/python'
const DESIGNS = args.designs || []
const NOTES = args.notes ? '\nNOTES FROM THE COORDINATOR\n' + args.notes + '\n' : ''

const CONTEXT = `THE PROJECT
A Python package simulates the development of the blood vessels of the healthy human retina: for one eye (one seed) the arteriole tree and the venule tree in one plane, with calibers down to about 8 um. It is being extended with the capillary beds, the depth of every vessel and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images with exact labels can pre-train machine-learning algorithms. The aim of this stage: healthy eyes, realistic enough for that use.

WHERE THINGS STAND
- Round 1: three prototypes of the capillary beds (${D}/mesh, ${D}/units, ${D}/growth). Judges measured them and a blind panel told every simulated tile from the real ones (real 81 to 94 of 100, designs 5 to 10): honeycombs of closed cells, no terminal ring round the avascular zone, a deep slab without lobules, lines too smooth (${D}/judging/panel.md, anatomy.md, engineering.md). One specification was written from all three: ${D}/capillaries_spec.md (final, version 2). Its pattern of a bed is a honeycomb and it names the look as its largest open risk.
- Round 2: three designers each replaced only the pattern of the beds and the ring round the avascular zone, starting from the prototype "units" and keeping its layer model, zone outline, drawn vessels in depth and exchange format: ${R2}/lobules (units that histology describes), ${R2}/sprouts (growth by local rules), ${R2}/fitted (a random graph fitted to statistics of real beds). Each folder: design.md, proto/ (with a README that says how to build a field), networks/ (seeds 6001 to 6008 as 3 mm fields at the fovea, seed 6001 as a 6 mm field), sheets/, measured.json, log.md. What the designers reported, for orientation only and not to be trusted: ${JSON.stringify(DESIGNS)}
- The instrument: two prototypes were judged and neither passes (${D}/judging_instrument/measure.md, panel.md). The specification written from them is ${D}/instrument_spec.md. Its core was tested in small scripts (${D}/judging_instrument/spec_work/scripts/e3_core_chain.py and e6_slab_rule_display.py; results in spec_work/e3, e5, e6; the log spec_work/LOG.md says what each experiment showed): occupancy of 5 um depth cells, a beam of 8.6 um, the saturating overlap law in the plane of each cell with constant 0.32 and no thinning in depth, log-normal speckle per cell (CV 0.45) before the maximum over the cells of a slab, a display per device. With it the brightness of capillaries against wide vessels, the beading of capillaries and the grain of wide vessels come out as in real AngioVue, Triton and PLEX Elite pictures. Which beds a slab holds: AngioVue and (by the pictures, against the published offsets) Triton: nerve-fibre and superficial beds above, intermediate and deep beds below; PLEX Elite (Zeiss rule): three beds above, the deep bed alone below.
- The main test (${E}/protocol.md, results.md, results_dev.md): a network trained on simulated pictures alone is scored on real labels; a simulator must beat a tuned filter, a set of random curves without anatomy and the earlier public simulator. A development mode scores on the training and validation parts of the real sets so that the test parts stay unseen.
${NOTES}
WHAT THIS STAGE DECIDES
Which pattern goes into the package: one of the three, a combination (say, one design's superficial bed and another's deep bed), or none if none is better than round 1.

RULES OF EVIDENCE
- No composite realism score. Report each quantity by itself, real beside simulated, by one measurement applied to both.
- Test parts stay unseen by everything that shapes the simulator. Giarratano's traced regions 1 to 30 are the development part, 31 to 55 the test part (${E}/splits.json); of ROSE-1 only the training folders may be measured; OCTA-500 is not for fitting. OCTAGON, AROMA and the reference figures are in no test.
- The ROSE data under ${N}/octa/restricted are restricted (read its README.txt): numbers only; any picture that shows a ROSE image goes under ${N}/octa/restricted/_sheets/round2_judging/ and nowhere else; no ROSE image in any panel.
- Every rater so far was an AI vision model; that is weak evidence, and reports say so.

TOOLS AND RULES
- Python: ${PY} script.py  (import interchange as ix: ix.load(prefix) gives nodes, segments, meta). The prototypes run on this pinned copy of the engine (${PIN}/src). Growing an eye: from vivarium_eye_vessels.retina import plexus; state = plexus.run(seed) (about 6 s).
- Real pictures on disk: ${N}/octa/data/inventory_checked.md says what each set is. OCTAGON (Topcon Triton, healthy eyes by age group, 3 mm: angio3superf.tif and angio3prof.tif), AROMA (Zeiss PLEX Elite, 3 mm: SuperficialAngioEnface and DeepAngioEnfaceProjectionRemoved, quality grades), Giarratano (Optovue AngioVue superficial regions of 91 x 91 px with every visible vessel traced by hand).
- Independent measuring code that applies to real and rendered pictures alike: ${D}/judging_instrument/measure_code/ (measures.py with its tests, realdata.py for reading the real sets). The anatomy judge's code of round 1, for networks: ${D}/judging/anatomy_code/.
- The machine has four cores and 15 GB of memory that other jobs share, and it restarted once under load: one process at a time, no parallel pools, keep any process under about 2 GB, make scripts resumable.
- Disk is limited (keep it small: PNG and parquet, delete what you no longer need).
- Write only under ${J}/ (and the restricted sheets folder named above). Do not edit the designers' folders, the specifications, the harness or the repository; copy what you need to change.
- Keep a running log of every hypothesis, what you ran and what came out, in your own folder.
- Put nothing that identifies a person or this project into any web request.`

const RENDERER_SCHEMA = {
  type: 'object',
  properties: {
    folder: { type: 'string' },
    how_to_call: { type: 'string', description: 'the exact commands or function calls that render a network for a device and slab, with and without the loss rule, and that make the labels' },
    reads: { type: 'string', description: 'which networks it reads (each round 2 design, round 1 units) and what it needs from them' },
    agreement_with_the_experiments: { type: 'string', description: 'the numbers of E3 and E6 beside this renderer on the same networks' },
    floor: { type: 'string', description: 'what stands between the vessels (noise, tails) and how it compares with real pictures by measurement' },
    loss_rule: { type: 'string', description: 'the stand-in loss of capillaries: the rule, its one number per device, how it was set' },
    cost: { type: 'string' },
    limits: { type: 'array', items: { type: 'string' } },
  },
  required: ['folder', 'how_to_call', 'reads', 'agreement_with_the_experiments', 'floor', 'loss_rule', 'cost', 'limits'],
}

const ANATOMY_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    table: {
      type: 'array',
      items: {
        type: 'object',
        properties: { quantity: { type: 'string' }, target_or_real: { type: 'string' }, units_round1: { type: 'string' }, lobules: { type: 'string' }, sprouts: { type: 'string' }, fitted: { type: 'string' }, nearest: { type: 'string' } },
        required: ['quantity', 'target_or_real', 'units_round1', 'lobules', 'sprouts', 'fitted', 'nearest'],
      },
    },
    rules: {
      type: 'array',
      items: {
        type: 'object',
        properties: { design: { type: 'string' }, same_tissue_in_two_fields: { type: 'string' }, randomness_fixed_in_tissue: { type: 'string' }, reach: { type: 'string' }, joined_to_both_sides: { type: 'string' }, unseen_eyes: { type: 'string' }, cost: { type: 'string' }, flow: { type: 'string' }, fitted_on_test_parts: { type: 'string' }, faults: { type: 'array', items: { type: 'string' } } },
        required: ['design', 'same_tissue_in_two_fields', 'randomness_fixed_in_tissue', 'reach', 'joined_to_both_sides', 'unseen_eyes', 'cost', 'flow', 'fitted_on_test_parts', 'faults'],
      },
    },
    claims_not_reproduced: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'table', 'rules', 'claims_not_reproduced', 'verdict'],
}

const MEASURE_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    table: {
      type: 'array',
      items: {
        type: 'object',
        properties: { quantity: { type: 'string' }, slab_and_device: { type: 'string' }, real: { type: 'string' }, units_round1: { type: 'string' }, lobules: { type: 'string' }, sprouts: { type: 'string' }, fitted: { type: 'string' }, nearest: { type: 'string' } },
        required: ['quantity', 'slab_and_device', 'real', 'units_round1', 'lobules', 'sprouts', 'fitted', 'nearest'],
      },
    },
    what_still_separates_real_from_each_design: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'table', 'what_still_separates_real_from_each_design', 'verdict'],
}

const TILES_SCHEMA = {
  type: 'object',
  properties: {
    panel_a_dir: { type: 'string' },
    panel_b_dir: { type: 'string' },
    panel_c_dir: { type: 'string' },
    key_path: { type: 'string' },
    counts: { type: 'string' },
    how_made: { type: 'string' },
    trivial_differences_left: { type: 'array', items: { type: 'string' } },
    problems: { type: 'array', items: { type: 'string' } },
  },
  required: ['panel_a_dir', 'panel_b_dir', 'panel_c_dir', 'key_path', 'counts', 'how_made', 'trivial_differences_left', 'problems'],
}

const RATING_SCHEMA = {
  type: 'object',
  properties: {
    ratings_path: { type: 'string' },
    n_rated: { type: 'integer' },
    what_decided: { type: 'array', items: { type: 'string' } },
  },
  required: ['ratings_path', 'n_rated', 'what_decided'],
}

const SETS_SCHEMA = {
  type: 'object',
  properties: {
    sets: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, path: { type: 'string' }, slab: { type: 'string' }, images: { type: 'integer' }, label_fractions: { type: 'string' }, passes_the_harness_check: { type: 'boolean' } }, required: ['name', 'path', 'slab', 'images', 'label_fractions', 'passes_the_harness_check'] } },
    how_made: { type: 'string' },
    registration: { type: 'string', description: 'evidence that every label sits on its picture' },
    problems: { type: 'array', items: { type: 'string' } },
  },
  required: ['sets', 'how_made', 'registration', 'problems'],
}

const TRANSFER_SCHEMA = {
  type: 'object',
  properties: {
    results_path: { type: 'string' },
    table: {
      type: 'array',
      items: {
        type: 'object',
        properties: { set: { type: 'string' }, test: { type: 'string' }, score: { type: 'string' }, against_filter: { type: 'string' }, against_null: { type: 'string' }, against_earlier_simulator: { type: 'string' }, predicted_against_labelled_fraction: { type: 'string' } },
        required: ['set', 'test', 'score', 'against_filter', 'against_null', 'against_earlier_simulator', 'predicted_against_labelled_fraction'],
      },
    },
    differences_between_designs: { type: 'array', items: { type: 'string' }, description: 'each with its size, the spread between seeds beside it, and whether label fractions explain it' },
    not_run: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
  },
  required: ['results_path', 'table', 'differences_between_designs', 'not_run', 'verdict'],
}

const CHOICE_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    spec_path: { type: 'string' },
    panel_path: { type: 'string' },
    panel_result: { type: 'string' },
    choice: { type: 'string', description: 'the pattern of each bed and of the ring: whose, and why, in plain words' },
    evidence_for: { type: 'array', items: { type: 'string' } },
    evidence_against: { type: 'array', items: { type: 'string' } },
    still_gives_it_away: { type: 'array', items: { type: 'string' } },
    changes_to_the_specification: { type: 'array', items: { type: 'string' } },
    work_packages: { type: 'array', items: { type: 'string' } },
    open_risks: { type: 'array', items: { type: 'string' } },
    questions_for_the_owner: { type: 'array', items: { type: 'string' } },
  },
  required: ['report_path', 'spec_path', 'panel_path', 'panel_result', 'choice', 'evidence_for', 'evidence_against', 'still_gives_it_away', 'changes_to_the_specification', 'work_packages', 'open_risks', 'questions_for_the_owner'],
}

const ATTACK_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    faults: {
      type: 'array',
      items: {
        type: 'object',
        properties: { severity: { type: 'string', enum: ['the choice does not follow', 'blocks implementation', 'will give wrong anatomy', 'will look wrong', 'unclear', 'minor'] }, where: { type: 'string' }, fault: { type: 'string' }, evidence: { type: 'string' }, remedy: { type: 'string' } },
        required: ['severity', 'where', 'fault', 'evidence', 'remedy'],
      },
    },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'faults', 'verdict'],
}

const raterA = i => `You are a rater in a blind panel on medical images. You have experience looking at optical coherence tomography angiography (OCTA) of the human retina.
The directory ${J}/panel_a/ holds en face OCTA images of the central 3 x 3 mm of the retina, one per file, and manifest.json, which says for each file whether it is a superficial or a deep slab. Some images are real exports of clinical instruments (two different instruments), some are simulated. You are not told how many of each. The directory ${J}/panel_b/ holds small two-valued drawings of the vessels of a 0.9 x 0.9 mm region of a superficial slab, one per file: some were traced by a person from a real image, some were drawn from a simulated eye.
Read nothing outside these two directories: no other file or folder may be opened, listed or searched, and do not look for a key.
Look at every image (open each file and view it). For each image of panel_a give: a score from 0 to 100 for how likely it is a real export; a score from 1 to 10 for how natural the vessels and capillaries look as anatomy; a score from 1 to 10 for how natural it looks as a picture from an instrument (noise, sharpness, artifacts); and in a few words what decided it. For each drawing of panel_b give a score from 0 to 100 for how likely it was traced from a real image, and in a few words what decided it. Judge each image on its own; do not assume any share of real images.
Write ${J}/ratings/rater_${i}.json: {"panel_a": [{"tile": file name, "p_real": 0-100, "anatomy": 1-10, "instrument": 1-10, "why": "..."}], "panel_b": [{"tile": file name, "p_real": 0-100, "why": "..."}]} for every file. Then list the things that, in your eyes, give simulated images away, most telling first, separately for superficial slabs, deep slabs and drawings.`

const raterC = i => `You are a rater in a blind panel on medical images. You have experience looking at optical coherence tomography angiography (OCTA) of the human retina.
The directory ${J}/panel_c/ holds pictures that each show two en face OCTA images of the central 3 x 3 mm of the retina side by side, marked L and R, and manifest.json, which says for each file whether the two are superficial or deep slabs. In each picture either image may be a real export of a clinical instrument or a simulated one; both may be simulated.
Read nothing outside that directory: no other file or folder may be opened, listed or searched, and do not look for a key.
Look at every picture (open each file and view it). For each say which of the two images is more likely a real export of a clinical instrument, L or R, how sure you are from 50 (a coin toss) to 100, and in a few words what decided it; judge by the capillaries and their pattern before the noise.
Write ${J}/ratings/rater_${i}.json: a list of {"pair": file name, "more_real": "L" or "R", "sure": 50-100, "why": "..."} for every file. Then list what decided most of your choices, most telling first, separately for superficial and deep slabs.`

const EARLY = args.only === 'early'
const EARLY_NOTE = EARLY
  ? `
NOT ALL DESIGNS ARE THERE YET. The design fitted is still being made (its folder holds only notes). Work on lobules, sprouts and round 1 units now, and keep your code general: a design is a folder with networks/ and proto/, a network is a prefix in the exchange format. A colleague will run your code on fitted when it is delivered.`
  : ''

const ANATOMY_TASK = `YOUR TASK: measure the three round 2 designs yourself, and check the rules a pattern must keep.
Do not trust the designers' numbers and do not use their measuring scripts. The anatomy judge's code of round 1 (${D}/judging/anatomy_code/, with self-tests) is yours to extend; apply one code to the networks of all three designs and to networks of round 1's "units" for the same eyes (build them with ${D}/units/proto if a design folder does not hold them). Write under ${J}/anatomy/.
A. Anatomy, on the eight eyes of each design (3 mm fields) and the 6 mm field of eye 6001, against the targets of ${D}/capillaries_spec.md section 7 and the verified research (${N}/octa/research/plexuses_verified.md, depth_flow_verified.md):
 1. Per bed: capillary length per area (at 2 mm nasal in the 6 mm field; against distance from the foveal centre in the 3 mm fields), lumen diameters, loop areas and shapes of the projected bed, the length of a capillary between junctions and how far it bends, degrees and angles at junctions, direction of capillaries relative to the fovea and to the nearest arteriole and venule, and how density varies over a field and between eyes.
 2. The avascular zone and its ring: area, acircularity and axis ratio over the eight eyes (real: area 0.28 +- 0.10 mm2), whether the ring is closed, how its loops look in numbers (lengths, free ends), the density just outside.
 3. The deep bed: collecting venules per mm2 and their lumen, capillaries that converge on each, the size of a lobule, what feeds it; the capillary-free zone beside arterioles by calibre in the superficial bed.
 4. Wiring: blind ends, islands, pieces not joined to both an artery and a vein, crossings of two vessels at one depth without a junction.
 5. Flow, though the designers were not asked to solve it: solve each 3 mm network of eye 6001 with the solver and the boundary conditions that the specification names (${D}/growth/proto/hemo.py; specification section 5) and report capillary red-cell speed (median, spread, share nearly at rest; published 1.0 to 1.6 mm/s), since round 1's beds ran four to seven times too slow. Say if a network cannot be solved and why.
B. The rules, per design, by running its prototype yourself (one process at a time):
 6. The same tissue in two fields: the 3 mm field against the same region of the 6 mm field for eye 6001 and for one eye the designer never built (seed 6101), piece by piece.
 7. Randomness fixed in the tissue: read the code for generators with state and for anything read from the engine's generator; build one field twice in fresh processes with different PYTHONHASHSEED and compare bytes.
 8. Reach: build a field with a smaller halo and say how far a missing surrounding changes vessels.
 9. Unseen eyes: seeds 6101 to 6104 (take one with a small and one with a large avascular zone); cost and peak memory at 3 and 6 mm.
 10. What shaped the pattern: read design.md, log.md and the fitting scripts for numbers that were set on Giarratano regions 31 to 55 or on ROSE-1 test pictures, and say for each design whether a number of its generator leans on a test part.
Deliver ${J}/anatomy/report.md (the table: quantity, target or real value with its source, round 1 units, the three designs, which is nearest; then per design what it gets wrong that its designer did not say; then claims you could not reproduce) and ${J}/anatomy/report.json.`

const ANATOMY_PROMPT = `${CONTEXT}

${ANATOMY_TASK}${EARLY_NOTE}`

const ANATOMY_EXTEND_PROMPT = `${CONTEXT}

YOUR TASK: extend a colleague's independent measurement to the designs that were delivered after it.
A colleague measured the designs that were there (lobules, sprouts and round 1 units) with one code: ${J}/anatomy/ (report.md, report.json, the code and its self-tests). The colleague's summary, for orientation only: ${JSON.stringify(args.anatomy || null)}
Run the same code on every design that the report does not hold yet (the design fitted: ${R2}/fitted), for every item of the task below, add its column to every table and say for every row which design is now nearest. Do not redo what stands; if you find a fault in the colleague's code while using it, fix it for every design and say so. Rewrite the report as one report of all designs.
The colleague's task, which is now yours for the missing designs:
${ANATOMY_TASK}`

const RENDERER_PROMPT = `${CONTEXT}

YOUR TASK: build the one renderer through which every design is judged, and show that it can be trusted.
Write under ${J}/render/. Start from the two experiment scripts of the instrument specification (e3_core_chain.py and e6_slab_rule_display.py, above) and read the specification's chapters on the acquisition, the presets and the display, and the entries of spec_work/LOG.md from 05:55 on. If the specification was changed by its attack since those scripts ran (${D}/judging_instrument/spec_attack.md and spec_answers.md, if they exist), follow the final text and say what you changed.
1. One module that takes a network in the exchange format that the round 2 prototypes write (nodes, segments with bed labels, layer file; check all three designs and round 1 "units") and a device (angiovue_3mm, 304 px at 9.87 um; triton_3mm, 320 px; plex_3mm, 300 px) and gives the superficial slab, the deep slab and the slab of both, by the core chain as it stands in the experiments: depth cells, beam, overlap law per cell, speckle per cell before the maximum, the display of the device (ceiling for Triton, local background for PLEX Elite, the gain of the deep slab), slabs by the bed rule of the device given above. A fixed noise seed gives a fixed picture.
2. The floor. Raters said of every rendered tile so far that the ground between the vessels is too clean. Add the static noise and the tails of signal under large vessels as the specification describes them (taking code from ${D}/export/proto where it helps), and set their numbers per device on statistics that the instrument alone decides, measured with measures.py on real pictures of that device and on your renders: the share of black pixels, the grey beside a ridge, single hot pixels, the grey levels inside the avascular zone. Never fit on density, skeleton length, median grey or the size of the zone: those belong to the networks under judgement. For AngioVue use only ROSE-1 training pictures and Giarratano regions 1 to 30 as real evidence.
3. No motion: no displaced rows, no bright or dark full-width lines, no blinks. Raters named full-width lines as a tell, and this stage judges patterns.
4. A stand-in for the loss of capillaries. The round 2 networks carry no solved flow, so the flow response of the specification cannot act, and saturated renders hold more capillary length than real pictures of some devices. Offer every render in two forms: every capillary, and after one stand-in loss rule that is the same for every design: a weight per capillary strand from a hash of its place (fixed in the tissue, not in the picture), with one number per device, set on round 1 "units" networks of four eyes so that the rendered superficial skeleton length (measures.py) equals the real median of that device (none for a device whose saturated renders already lie inside the real range). Say what the number is. The rule must not look at which design a network comes from.
5. Labels of what a picture shows, on the picture's grid and registered to it: the centre lines and the lumen masks of the vessels in a slab, by bed and by kind (wide vessel or capillary), and a two-valued drawing of "every visible vessel" of the superficial slab as a person would trace it (the stroke width of Giarratano's tracings, measured on regions 1 to 30; visible means: its noise-free ridge stands above the noise there, after the loss rule).
6. Show that it can be trusted: on round 1 networks it reproduces the tables of E3 and E6 within the spread between noise seeds (say where not); labels sit on their pictures (a registration check by correlation of the label with the picture under small shifts); one sheet per device with a real picture beside a render of each design's eye 6001, both forms, both slabs (no ROSE image); cost per picture.
Deliver the module, a README.md that says exactly how to call it, a test script, the sheets under ${J}/render/sheets/, and ${J}/render/report.md with the numbers.${EARLY_NOTE}`

const RENDERER_UPDATE_PROMPT = `${CONTEXT}

YOUR TASK: bring the renderer of this stage up to date.
A colleague built the one renderer through which every design is judged: ${J}/render/ (README.md, report.md, tests, sheets). The colleague's summary, for orientation only: ${JSON.stringify(args.renderer || null)}
What has changed since: ${args.renderer_update || ''}
Change the renderer accordingly and keep its earlier forms callable under their names, so that results made with them can be made again. Check that it reads the networks of every design that is there now (${R2}/fitted/networks among them), run its tests and its checks of trust again (the experiments' tables on round 1 networks, registration of labels, cost), and bring README.md, report.md and the sheets up to date. Say exactly what a caller has to change.`

const anatomyThunk = () => args.anatomy
  ? agent(ANATOMY_EXTEND_PROMPT, { label: 'judge:anatomy-rest', phase: 'Judge', schema: ANATOMY_SCHEMA })
  : agent(ANATOMY_PROMPT, { label: 'judge:anatomy', phase: 'Judge', schema: ANATOMY_SCHEMA })
const rendererThunk = () => !args.renderer
  ? agent(RENDERER_PROMPT, { label: 'tool:renderer', phase: 'Renderer', schema: RENDERER_SCHEMA })
  : (args.renderer_update
    ? agent(RENDERER_UPDATE_PROMPT, { label: 'tool:renderer-update', phase: 'Renderer', schema: RENDERER_SCHEMA })
    : Promise.resolve(args.renderer))

phase('Renderer')
if (EARLY) {
  const early = await parallel([anatomyThunk, rendererThunk])
  return { anatomy: early[0], renderer: early[1] }
}
const judged = await parallel([
  anatomyThunk,
  () => rendererThunk().then(renderer => {
    phase('Judge')
    const RENDER = `THE RENDERER
Every design is looked at through one renderer, built and checked by a colleague: ${J}/render/ (README.md first, report.md for what it can and cannot be trusted with). What the colleague reported: ${JSON.stringify(renderer)}
Use it as it is and do not tune it. Where you find it wrong, say so in your report and work around it in a copy.`
    return parallel([
      () => agent(
        `${CONTEXT}

${RENDER}

YOUR TASK: matched measurements. Measure real pictures and rendered pictures of each design with one code and say, quantity by quantity, which design is nearest to real and what still separates each from real.
Write under ${J}/measure/. Render the eight eyes of each design and of round 1 "units" (the same eight seeds; build missing networks with ${D}/units/proto) for triton_3mm, plex_3mm and angiovue_3mm, superficial and deep, in both forms of the renderer (every capillary; after the stand-in loss). Real: OCTAGON healthy eyes (Triton), AROMA scans graded good (PLEX Elite), and for AngioVue the ROSE-1 training pictures (numbers only) and Giarratano regions 1 to 30.
1. The measures of ${D}/judging_instrument/measure_code/measures.py that depend on the network: skeleton length per area, vessel density by its fixed rule, median grey, the size and shape of the avascular zone in the picture, and their spread between eyes (real eyes differ; do simulated ones differ as much?).
2. What the raters of round 1 named, turned into numbers on real and rendered pictures alike (write the code, test each measure on synthetic pictures whose answer you know, and put the tests beside the code): the share of the dark ground that lies in closed cells and the distribution of cell areas and shapes; free ends per mm2; the length and bending of a capillary piece between junctions; how strongly capillaries run toward the fovea near the zone; a capillary-free margin along arterioles; in the deep slab the fans that converge on a venule (a measure of convergence or of star-shaped centres per mm2, and how density varies over the field); the raggedness of the zone's border and whether a ring of loops bounds it; the look of a line (beading along a capillary, width, how often it breaks).
3. On two-valued drawings: Giarratano's tracings of regions 1 to 30 against the renderer's "every visible vessel" drawings of the same size cut from the simulated superficial slabs at matching distances from the fovea (the regions' places are in the data set's description or can be estimated from the zone): vessel fraction, skeleton length, cell areas and shapes, piece lengths, junction angles, and the spread between regions.
4. For each quantity the real distribution (median, spread between eyes), each design's, and a plain statement: inside the real spread, near, or outside, and on which side. One table per device and slab. No sum over rows.
5. Look as well as measure: for each design the two things that would give it away first to a rater who knows real pictures, with a crop that shows it beside a real crop at the same scale (sheets under ${J}/measure/sheets/; no ROSE image).
Deliver ${J}/measure/report.md and report.json.`,
        { label: 'judge:measure', phase: 'Judge', schema: MEASURE_SCHEMA },
      ),
      () => agent(
        `${CONTEXT}

${RENDER}

YOUR TASK: prepare three blind panels. You make the tiles and keep the key; you do not rate.
Write under ${J}/panel_work/, the tiles to ${J}/panel_a/, ${J}/panel_b/ and ${J}/panel_c/, and the key to ${J}/key/key.json (that directory holds nothing else; nothing in the panel directories may reveal the key).
A rule for all three: every tile shows an eye of its own. In the first panels two simulated eyes were reused across tiles and the raters recognised the wide vessels. So build new eyes: for each simulated tile a seed that no other tile of any panel uses (seeds from 6201 up), grown with the pinned engine and built with the prototype of the design the tile is for (round 1 "units" from ${D}/units/proto as the control that should be recognised). Real tiles: every one from a different person.
Panel A, single images (about 52): real 3 mm slabs at their native grids, superficial and deep, from OCTAGON healthy eyes (Triton) and AROMA scans graded good (PLEX Elite), five of each kind; simulated: for each of the four sources (lobules, sprouts, fitted, units of round 1) two superficial and two deep tiles per device, rendered with the device's preset after the stand-in loss, with different noise seeds. manifest.json gives for each file only its name and whether it is a superficial or a deep slab.
Panel B, drawings (about 32): 12 of Giarratano's tracings from regions 1 to 30 (two-valued, 91 x 91 px) and, for each of the four sources, five drawings of "every visible vessel" from the renderer, cut at 91 x 91 px from AngioVue superficial slabs at distances from the fovea like those of the real regions, each from an eye of its own. One format for all: the same size, the same two grey values, the same stroke look (measure stroke width and vessel fraction per group and say what remains).
Panel C, pairs (about 36 pictures): each picture shows two tiles side by side at the same size, marked L and R: for every pair of the four sources, for each device and slab, one picture with one tile of each (left and right by a fixed random draw), plus eight pictures that pair a real tile with a simulated one, plus four that pair two real tiles. Tiles of panel C are new eyes as well.
For all panels: one image per file, no text but the marks L and R, no border, no file name that tells the source, one resampling method for real and simulated; where real exports carry marks (logos, scale bars), crop real and simulated alike. Measure per group what could separate the groups trivially (image size, bit depth, file size, mean grey, grey histogram ends, a border, JPEG traces) and equalise or report it. Shuffle with a fixed seed. Look at a sample of each panel before you deliver. No ROSE image anywhere.`,
        { label: 'panel:tiles', phase: 'Judge', schema: TILES_SCHEMA },
      ).then(tiles => {
        phase('Panel')
        return parallel([
          ...[1, 2, 3].map(i => () => agent(raterA(i), { label: 'panel:rater' + i, phase: 'Panel', schema: RATING_SCHEMA })),
          ...[4, 5, 6].map(i => () => agent(raterC(i), { label: 'panel:rater' + i, phase: 'Panel', schema: RATING_SCHEMA })),
        ]).then(ratings => ({ tiles, ratings }))
      }),
      () => agent(
        `${CONTEXT}

${RENDER}

YOUR TASK: make training sets from each design for the main test.
Write under ${J}/sets/. A pilot made such sets for the round 1 prototypes: ${N}/octa/pilot/ (sets.md says how, code/ holds the scripts, among them label_rules.py with the label policies of the real sets, mended by an independent check: ${N}/octa/pilot/check.md). Reuse its code and its label rules; replace its two instruments by the renderer.
1. For each of lobules, sprouts, fitted and round 1 "units": 24 new eyes (seeds 6301 to 6324, the same seeds for every design, even seeds mirrored), each built as a 3 mm field at the fovea with the design's prototype and rendered as angiovue_3mm (304 px at 9.87 um) with four noise seeds: the superficial slab and the deep slab, after the stand-in loss. Per design one superficial set and one deep set in the layout the harness reads (${E}/protocol.md section 6: meta.json, images/, labels/all, large, thick, thin for a superficial set; labels/thin for a deep set), names e<seed>_a<k>.png so that the last tenth of the names are whole eyes.
2. The label rules come from the pilot (set on training parts only). Report the pixel fraction of each label beside the real training part's.
3. Check each set with the harness's own check (evaluate_simulated.py --check-only) and check registration (the pilot's label_registration_check.py or the renderer's).
Deliver ${J}/sets/README.md with what a user of the sets must know.`,
        { label: 'sets:make', phase: 'Judge', schema: SETS_SCHEMA },
      ).then(sets => {
        phase('Transfer')
        return agent(
          `${CONTEXT}

YOUR TASK: the pre-training test of the round 2 designs, on the development parts.
Training sets were made from each design through one renderer: ${J}/sets/ (README.md). What their maker reported: ${JSON.stringify(sets)}
The harness: ${E}/ (code/README.md; protocol.md sections 6, 9.3, 9.4 and 11; the bar on the development parts in results_dev.md). The command for one set:
  OCTA_EVAL_THREADS=1 OMP_NUM_THREADS=1 ${E}/venv/bin/python -I ${E}/code/evaluate_simulated.py --set /absolute/path/to/SET --tag NAME --nets unet --dev --seeds 0 --tests octa500_3m,rose1_svc,giarratano     (a superficial set; --tests rose1_dvc for a deep set)
Rules: development mode only (no test part, no few-label run); one training process at a time while the load average is above 3, never more than two; a tag names one set (use tags that begin with r2_); do not change the harness or the sets; a training takes four to six minutes.
1. Seed 0 for the four superficial sets on octa500_3m and rose1_svc (the two tests that separate a simulator from random curves), then on giarratano, then the four deep sets on rose1_dvc; then seed 1 on octa500_3m and rose1_svc.
2. Report ${J}/transfer/results.md and results.json: per test a table with every set beside the bar (best filter, null set, earlier simulator), differences on the same images, the spread between seeds beside every difference between designs, and how much of a difference is label fraction rather than picture (score the networks at thresholds that give the same predicted fraction).
3. If the pilot of round 1 has results (${N}/octa/pilot/results.md), put the same design "units" through both and say what the new renderer changed.
Say plainly which differences between designs are larger than the spread and which are not; under a point is nothing.`,
          { label: 'transfer:runs', phase: 'Transfer', schema: TRANSFER_SCHEMA },
        ).then(runs => ({ sets, runs }))
      }),
    ]).then(parts => ({ renderer, measure: parts[0], panel: parts[1], transfer: parts[2] }))
  }),
])

const anatomy = judged[0]
const rest = judged[1] || {}

phase('Choice')
const choice = await agent(
  `${CONTEXT}

YOUR TASK: choose the pattern of the capillary beds that goes into the package, from the evidence, and write it down so that it can be built.
Evidence produced by independent judges, each with a report on disk:
- Anatomy and rules (${J}/anatomy/report.md): ${JSON.stringify(anatomy)}
- The renderer (${J}/render/report.md): ${JSON.stringify(rest.renderer)}
- Matched measurements (${J}/measure/report.md): ${JSON.stringify(rest.measure)}
- Three blind panels: tiles in ${J}/panel_a, panel_b, panel_c, the key in ${J}/key/key.json, ratings in ${J}/ratings/ (raters 1 to 3: single images and drawings; raters 4 to 6: pairs). What tile maker and raters returned: ${JSON.stringify(rest.panel)}
- The pre-training test on development parts (${J}/transfer/results.md): ${JSON.stringify(rest.transfer)}
1. Score the panels yourself from the ratings and the key and write ${J}/panel.md: panel A by source, slab, device and rater (mean probability of being real, share above 50, anatomy and instrument scores, the reasons sorted into faults of the vessels and faults of the picture); panel B by source; panel C as wins and losses between every two sources and against real tiles, with the raters' sureness, and whether the three raters agree. Compare with the panels of round 1 (${D}/judging/panel.md, ${D}/judging_instrument/panel.md) only where the comparison is fair, and say where it is not (another renderer, other eyes). Three AI vision models are weak evidence: say what the panels support and what they do not.
2. Read the three designs in full (design.md, their code where the text is unclear, their own lists of what still gives them away).
3. Choose, bed by bed and for the ring: one design's pattern, a combination, or round 1's if nothing is better. No composite score: set the rows of evidence side by side and argue. A pattern that breaks a rule (the same tissue in two fields, randomness fixed in the tissue, bounded reach, joined to both sides, seconds per field) can only be chosen with the repair named and costed. Where the evidence does not decide, take the simpler pattern and say so.
4. Write ${J}/choice.md (the choice and the argument, at most 2,000 words, with what a rater would still name) and ${D}/capillaries_spec_beds_round2.md: the replacement of the bed generators in ${D}/capillaries_spec.md (its section 3 and whatever of sections 1, 4, 5, 7, 8, 9 and the appendix changes with it), written so that an engineer can build it without the design folders: the algorithm of each bed and of the ring step by step, every parameter with its value and where it comes from, which numbers must be set again on the development parts because a designer set them on a test part, the targets and tests that change, and the work packages for the beds, the fields and the wiring in an order that can be built and tested piece by piece. Keep everything of the specification that the choice does not touch, and say which of its open questions the choice settles.`,
  { label: 'choice:write', phase: 'Choice', schema: CHOICE_SCHEMA },
)

const attack = await agent(
  `${CONTEXT}

YOUR TASK: break a choice before it is built.
A colleague chose the pattern of the capillary beds from the evidence of this stage and wrote ${J}/choice.md, ${J}/panel.md and ${D}/capillaries_spec_beds_round2.md. The colleague's summary, for orientation only: ${JSON.stringify(choice)}
Assume it has faults. Look for:
- A choice that the evidence does not carry: score the panels again from ${J}/ratings/ and ${J}/key/key.json with code of your own; check each claim of choice.md against the judges' reports (${J}/anatomy/report.md, ${J}/measure/report.md, ${J}/transfer/results.md); a difference that rests on one rater, one eye, one device or one seed; a tell of the tiles that is not the pattern (image format, the renderer, the loss rule) and favours one source; evidence against the chosen pattern that the argument leaves out.
- Steps of the written pattern that cannot be built as written, that are not a function of the tissue, that have no bounded reach, or that cannot meet a target by construction; run the chosen prototype pieces where you can.
- Glue: a combination of two designs whose assumptions do not fit (one design's superficial bed feeding another's deep bed; a ring made for another outline); numbers taken from a designer that a judge did not reproduce; numbers that lean on a test part and are not marked to be set again.
- Conflicts with the rest of the specification (${D}/capillaries_spec.md) and with what the instrument needs of a network (${D}/instrument_spec.md, its chapter on requirements).
For each fault give the place, the evidence (what you ran or read) and a remedy. Write ${J}/choice_attack.md.`,
  { label: 'choice:attack', phase: 'Choice', schema: ATTACK_SCHEMA },
)

const final = await agent(
  `${CONTEXT}

YOUR TASK: answer an attack on the choice of the capillary pattern and put the written pattern into its final form.
${J}/choice.md and ${D}/capillaries_spec_beds_round2.md were written from the evidence of this stage; an independent reader tried to break them: ${J}/choice_attack.md. The faults: ${JSON.stringify(attack)}
For each fault: check it (run or read what it cites). If it is real, change the choice or the written pattern so that the fault is gone and say in ${J}/choice_answers.md what you changed; if it is not real, say why with the evidence. If the attack shows that the evidence does not carry the choice, change the choice or say plainly that the evidence does not decide and take the simpler pattern. Do not weaken a target to make a fault disappear. Then read the written pattern once more as the engineer who has to build it tomorrow and fix what is unclear. Keep the attacked versions beside the final ones with _v1 in their names.`,
  { label: 'choice:final', phase: 'Choice', schema: CHOICE_SCHEMA },
)

return { anatomy, renderer: rest.renderer, measure: rest.measure, panel: rest.panel, transfer: rest.transfer, choice, attack, final }
