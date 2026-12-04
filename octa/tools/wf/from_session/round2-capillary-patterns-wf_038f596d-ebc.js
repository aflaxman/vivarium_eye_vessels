export const meta = {
  name: 'round2-capillary-patterns',
  description: 'Round 2: three designers each replace the capillary pattern of the beds, working against what blind raters said gives simulated slabs away',
  phases: [
    { title: 'Design', detail: 'three stances on the pattern of the beds, each with a prototype, networks for eight eyes and pictures beside real slabs' },
  ],
}

const N = args.scratch
const D = N + '/octa/design'
const R2 = N + '/octa/round2'
const PIN = N + '/wt/engine_pin'
const PY = 'PYTHONPATH=' + PIN + '/src:' + D + '/kit SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /opt/vev/bin/python'

const CONTEXT = `THE PROJECT
A Python package simulates the development of the blood vessels of the healthy human retina: for one eye (one seed) the arteriole tree and the venule tree in one plane, with calibers down to about 8 um. It is being extended with the capillary beds, the depth of every vessel and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images with exact labels can pre-train machine-learning algorithms.

WHERE THINGS STAND
Round 1: three designers each built a prototype of the capillary beds (${D}/mesh, ${D}/units, ${D}/growth: design.md, proto/, networks/). Judges measured them (${D}/judging/anatomy.md: every design against the anatomical targets; ${D}/judging/engineering.md: the code tried on unseen eyes) and a blind panel scored rendered slabs beside real exports (${D}/judging/panel.md; the raters' scores and reasons in ${D}/judging/ratings/, their working logs in ${D}/judging/logs/ and ${D}/judging/rater_3_work/). One specification was written from all of it: ${D}/capillaries_spec.md (it is being attacked and revised while you work; read sections 0, 2, 3, 6 and 7, and section 10 for its open risks).

The result that sets your task: the raters told every simulated tile from the real ones. Real slabs scored 81 to 94 out of 100 for being real, the three designs 5 to 10, a crude control 5. What they named, most telling first:
- Superficial slab: the capillary bed is missing or thin, or it is a honeycomb: polygon cells of one size with thin straight edges of one width and brightness, equally dense from edge to edge; no radial run of capillaries toward the fovea; no capillary-free margin along the arterioles. The avascular zone has no terminal ring: real zones are bounded by a ring of capillary loops with curled ends and differ in size and shape from eye to eye. Twigs end free in the tissue; vessels cross without joining.
- Deep slab: no lobular order: a foam of closed polygon cells of even size, where real deep slabs are built of fans of curved capillaries that converge over 100 to 200 um on collecting venules (vortices), with stems and side ribs, and a density that varies over the field. Bright star nodes with five to eight straight spokes in place of vortex centres. The avascular zone is a sharp-edged round hole where the real one is a soft hollow with a ragged border.
- Lines: unbroken smooth tubes of even width and brightness; real capillaries look like wavy chains of grains or blunt worm-like pieces with a local direction.
The specification could only choose among the three prototypes, and for the pattern of a bed it had to take a honeycomb between hard-core cells; it names the look as its largest open risk. Everything else it fixes stands: the layer model, the outline of the avascular zone, the depth of the drawn vessels and their crossings and the courses of capillaries come from the prototype "units"; randomness is fixed in the tissue; a bed is a function of fields (how dense, which direction, where absent) with bounded reach.

YOUR ROUND
Replace the pattern of the beds, and nothing else. Start from a copy of the prototype "units" (${D}/units/proto, described in ${D}/units/design.md; ${D}/judging/engineering.md says how it is called and what its faults are) and put your pattern in place of its beds: the superficial bed, the intermediate bed, the deep bed, and the terminal ring round the avascular zone. Keep its layer model, its zone outline, its drawn vessels in depth and its exchange format with the layer file. You may take pieces of the other two prototypes.

RULES THAT A PATTERN MUST KEEP
- It is a function of the eye: the same seed gives the same bed, in every field of view that contains a place (build the 3 mm field and check it against the same region of a 6 mm field). Every random choice is a hash of whole-number names of the tissue (a lattice cell, a tissue site), never a draw from a generator with state, and never from the engine's generator.
- Bounded reach: what is built at a place depends on what lies within a fixed distance of it (say how far).
- The trees of the eye are not changed. Twigs of the node table thinner than about 15 um may be treated as vessels of the bed (the specification's section 4).
- Every capillary is joined to the arterial and to the venous side: no blind ends, no islands. The deep bed is fed from the intermediate bed and drained by collecting venules (3 to 9 per mm2, lumen about 19 um) that rise to the veins.
- Capillary lumen about 6.5 um with a spread; length per area per bed near the targets of the specification's section 7 (at 2 mm nasal about 27, 24 and 22 mm per mm2 in the superficial, intermediate and deep bed), falling toward the avascular zone as measured.
- A 3 mm field in seconds, not minutes, in one process under 2 GB.
- Flow need not be solved in this round. If your pattern needs a direction of drainage, compute it from geometry.

EVIDENCE TO WORK AGAINST
- Real exports on disk (${N}/octa/data/inventory_checked.md says what each set is): OCTAGON (Topcon, healthy eyes, 3 mm: angio3superf.tif and angio3prof.tif; 6 mm), AROMA (Zeiss, superficial and deep with projections removed), Giarratano (91 x 91 px regions of Optovue superficial slabs with every visible vessel traced by hand: the nearest thing to a drawing of a real superficial bed), the open-access figures of histology and of the separate beds in ${N}/octa/data/reference_figures.
- Restricted: ${N}/octa/restricted (ROSE-1: Optovue superficial and deep slabs with labels; read its README.txt): looking and measuring only; any picture that shows a ROSE image goes under ${N}/octa/restricted/_sheets/round2/ and nowhere else; nothing but numbers may be taken from it into your generator.
- The verified research: ${N}/octa/research/plexuses_verified.md and depth_flow_verified.md.
- An instrument to look through: the prototype ${D}/export/proto (README.txt first). Work on a copy and do not tune it. It is known to draw capillaries about 1.7 times too bright and too clean, so judge the pattern through it, not the brightness. An independent set of measurements that can be applied to real and rendered pictures alike is ${D}/judging_instrument/measure_code/measures.py (with its tests); the anatomy judge's measurements on a network are in ${D}/judging/anatomy_code/.

HOW TO WORK
Look, compare, fix, at least four times round: build a bed, draw it (as plain lines per bed, and through the instrument), put it beside real slabs at the same scale, write down what would give it away to the raters above, change the generator, repeat. Measure as well as look: on the traced Giarratano regions and on your own drawing of the superficial bed, with one code, the distribution of loop areas and shapes, the length of a capillary between junctions and how far it bends, the angles at junctions, the direction of capillaries relative to the fovea and how density varies; on real and rendered deep slabs the measures that can be taken from a picture. A pattern that meets the numbers and still looks made is not done; one that looks right and misses the numbers is not done either. Keep a running log of every hypothesis, what you tried and what came out.

TOOLS AND RULES
- Python: ${PY} script.py  (import interchange as ix). The engine in the repository changed on 3 December; use this pinned copy of it (${PIN}/src), on which all three prototypes of round 1 run. Growing an eye: from vivarium_eye_vessels.retina import plexus, network; state = plexus.run(seed) (about 6 s). Eyes: seeds 6001 to 6008.
- The machine has four cores and 15 GB of memory that other jobs share, and it restarted once under the load: one process at a time, no parallel pools, keep any process under about 2 GB, write results as you go and make scripts resumable.
- Disk is limited: PNG and parquet only, delete what you no longer need.
- Write only under your own folder (and the restricted sheets folder). Do not edit the round 1 folders, the specification or the repository.
- Put nothing that identifies a person or this project into any web request.`

const DESIGN_SCHEMA = {
  type: 'object',
  properties: {
    stance: { type: 'string' },
    design_path: { type: 'string' },
    summary: { type: 'string', description: 'the pattern of each bed and of the ring in plain words, 150 to 250 words' },
    what_is_new: { type: 'array', items: { type: 'string' } },
    networks: { type: 'array', items: { type: 'string' } },
    sheets: { type: 'array', items: { type: 'string' } },
    numbers: {
      type: 'array',
      items: {
        type: 'object',
        properties: { quantity: { type: 'string' }, real_or_target: { type: 'string' }, mine: { type: 'string' }, round1_units: { type: 'string' }, verdict: { type: 'string', enum: ['meets', 'near', 'misses', 'not measured'] } },
        required: ['quantity', 'real_or_target', 'mine', 'verdict'],
      },
    },
    rules_kept: { type: 'string', description: 'field independence, tissue-fixed randomness, reach, no blind ends, cost: each with what was run' },
    still_gives_it_away: { type: 'array', items: { type: 'string' }, description: 'what a rater would still name, most telling first' },
    cost: { type: 'string' },
  },
  required: ['stance', 'design_path', 'summary', 'what_is_new', 'networks', 'sheets', 'numbers', 'rules_kept', 'still_gives_it_away', 'cost'],
}

const STANCES = [
  {
    key: 'lobules',
    brief: `YOUR STANCE: build each bed from the units that histology and the raters describe. In the deep bed, lobules: capillaries that converge in fans of curved vessels, with stems and side ribs, on a collecting venule at the centre of each lobule (a vortex of 100 to 200 um), neighbouring lobules joined at their borders. In the superficial bed, capillaries strung between an arteriole and its venule as elongated meshes with a radial order near the fovea and a capillary-free margin along the arteriole. In the intermediate bed whatever the sources show it to be. Round the avascular zone a terminal ring of capillary loops with an irregular outline. Decide what the units are from the evidence, then how they tile the tissue without seams and without repeating.`,
  },
  {
    key: 'sprouts',
    brief: `YOUR STANCE: let the pattern emerge from a growth process with local rules, as a real bed forms: sprouts that advance, turn, branch and join by rules of distance, direction and crowding, followed by rules that remove what a real bed loses, all without a solved flow. Aim at the irregularity of real beds: unequal loops, wavy courses, convergence on collecting venules as a result of where sprouts go and join, a ring round the avascular zone where sprouts stop and loop back. The first round's "growth" design ended in star nodes with straight spokes and an even honeycomb; read why (its design.md and the judges' notes) and avoid it. The process must still be a function of the tissue: it has to give the same vessels in any field that contains a place, so think about how a growth process can have bounded reach (growth in tiles with fixed borders, a fixed number of rounds, seeds on a tissue-fixed lattice).`,
  },
  {
    key: 'fitted',
    brief: `YOUR STANCE: treat a bed as a random planar graph whose statistics you measure on real beds and then reproduce. First measure what distinguishes a real bed, on the hand-traced Giarratano regions (superficial) and on real deep slabs: the distribution of loop areas and of loop shapes, the length and bending of a capillary between junctions, the angles and degrees at junctions, the direction of capillaries relative to the fovea and to the nearest arteriole and venule, how density varies over a field and between eyes, how the bed ends at the avascular zone. Then build the simplest generator whose graphs reproduce these distributions, component by component, checking each by matched measurement, and only then look. Nothing but fitted numbers may come from restricted data, and no piece of a real tracing may be copied into a pattern. Where the measurements show structure that a random graph does not give (fans on venules, a ring), add exactly that structure.`,
  },
]

phase('Design')
const designs = await parallel(STANCES.map(s => () => agent(
  `${CONTEXT}

${s.brief}

DELIVER, under ${R2}/${s.key}/:
- design.md: the pattern of each bed and of the ring, step by step, so that an engineer could build it; every parameter with its value and where it comes from (a source, a measurement of yours, or set by eye); what you changed against the specification and why; at most 3,000 words.
- proto/: the prototype (your copy of what you started from, with your pattern), with a README that says how to build a field.
- networks/: seeds 6001 to 6008 as 3 mm fields at the fovea and seed 6001 as a 6 mm field at the fovea, in the exchange format with the layer file that "units" writes.
- sheets/: for four eyes the superficial slab and the deep slab through the instrument copy beside real slabs of the same kind at the same scale; for one eye each bed alone as a plain line drawing with the drawn trees; a sheet that shows the pattern before and after each of your rounds of looking. No ROSE image in these sheets.
- measured.json and a table in design.md: your numbers against the targets and against real tracings and pictures, by matched measurement, with the same numbers for a network of round 1's "units" of the same eye.
- log.md: the running log.
Say plainly what a rater would still name.`,
  { label: 'design:' + s.key, phase: 'Design', schema: DESIGN_SCHEMA },
)))

return { designs }