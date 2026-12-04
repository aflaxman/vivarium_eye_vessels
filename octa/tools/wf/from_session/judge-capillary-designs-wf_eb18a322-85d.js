export const meta = {
  name: 'judge-capillary-designs',
  description: 'Judge three capillary designs: independent re-measurement, engineering trial, a blind panel on rendered slabs; then merge them into one specification and attack it',
  phases: [
    { title: 'Judge', detail: 'anatomy re-measured with independent code; engineering trial on unseen eyes; tiles for a blind panel' },
    { title: 'Panel', detail: 'three raters score shuffled real and simulated slabs without knowing which is which' },
    { title: 'Synthesis', detail: 'one specification from the three designs and the evidence' },
    { title: 'Attack', detail: 'an independent reader tries to break the specification; the author answers' },
  ],
}

const N = args.scratch
const REPO = '/home/user/vivarium_eye_vessels'
const D = N + '/octa/design'
const R = N + '/octa/research'
const J = D + '/judging'
const PY = 'PYTHONPATH=' + REPO + '/src:' + D + '/kit SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 /opt/vev/bin/python'

const CONTEXT = `THE PROJECT
A Python package (${REPO}; read CLAUDE.md and docs/model.md; read only, never edit it) simulates the development of the blood vessels of the healthy human retina: for one eye (one seed) the arteriole tree and the venule tree in one plane, with calibers down to about 8 um, artery/vein labels and flows. It is being extended with (a) the capillary beds and the depth of every vessel and (b) a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images of healthy eyes with exact labels can pre-train machine-learning algorithms (vessel and capillary segmentation, artery/vein, avascular zone, bed labels). Disease comes later.

WHERE THINGS STAND
Three designers each wrote a design for part (a) and a working prototype, from three stances:
- ${D}/mesh/   planar meshes seeded by what the growth state knows
- ${D}/units/  beds built from the units that anatomy describes
- ${D}/growth/ beds grown as development grows them (its written design.md may still be missing when you start: its networks, prototype and sheets are there; read the design when it appears)
Each folder holds design.md (the specification), proto/ (the prototype), networks/ (networks in the exchange format of ${D}/kit/interchange.py for seed 2001 and seed 57 on 3 mm fields at the fovea, seed 2001 on a 6 mm field at the fovea, seed 57 on a 4.5 mm field at the optic disc and seed 2001 on a 3 mm field 6 mm toward the temple and upward), sheets/ (pictures) and measured.json or a similar file (the designer's own measurements against targets). The designers' own summaries are in ${D}/_results_capillary_designs.json (mesh and units; growth when it has finished).
Evidence to judge against:
- ${R}/plexuses_verified.md, ${R}/depth_flow_verified.md (anatomy, depth, connections, flow: the verified tables of targets), ${R}/imaging_verified.md, ${R}/prior_work_verified.md, ${R}/code_integration_checked.md with ${R}/code_integration.md (what the package draws today, measured; use the average-eye numbers of the checked note: the eyes of seeds 2001 to 2006 have a sparse macula and wide calibers).
- Real images: ${N}/octa/data/inventory_checked.md (open data on disk; OCTAGON: Topcon superficial and deep slabs of healthy eyes, 3 and 6 mm; AROMA: Zeiss superficial, deep with projections removed and whole-retina slabs), ${N}/octa/data/reference_figures (open-access figures of the separate beds and of histology).
- Restricted: ${N}/octa/restricted (the ROSE datasets; read its README.txt and keep its rules: looking and measuring only; any picture that shows a ROSE image is written under ${N}/octa/restricted/_sheets/judging/ and nowhere else).
- An instrument prototype that draws far better than the crude one of the kit: ${D}/physics/proto/octa_instrument.py with ${D}/physics/design.md (section 6 gives its interface; presets for Optovue, Topcon and Zeiss patterns). The crude instrument ix.render of the kit draws every vessel too white and too wide, so through it every design looks more crowded than it is.

FACTS FOUND SINCE THE DESIGNERS STARTED
1. On the junction labels of ROSE-O (39 real 3 x 3 mm images) graders marked 17.2 +- 8.4 vessel crossings (median 16, range 4 to 37) and 80.5 +- 18.5 bifurcations per image. Today's trees have 78 artery-vein crossings in projection in a 3 x 3 mm field at the fovea, about 25 of them between two vessels of 15 um or more.
2. Two designers report that the drawn trees send about 25 arterioles and 20 venules across a circle of 1.2 mm about the fovea where histology counts about 9 pairs and OCTA about 7, and that this is the first thing that gives their superficial slabs away. The node table of an eye must stay as it is, but the three-dimensional network is a new structure: it may treat the thinnest drawn twigs differently from larger vessels (as part of a bed, without a capillary-free zone, or replaced by its own pathways), if that is argued.
3. First results of an evaluation on real labelled data (Dice against expert labels; classical filter / network trained only on an earlier simulator's images / network trained on real labels): every visible vessel of superficial 3 mm regions 0.87 / 0.85 / 0.90; large vessels 0.80 / 0.79 / 0.91; ROSE-1 superficial 0.72 / 0.67 / 0.78; ROSE-1 deep slab 0.15 / 0.12 / 0.50. The deep slab is where nothing without real labels works and where earlier simulators have nothing; the look of the deep bed and of the intermediate bed therefore matters most.

TOOLS AND RULES
- Python: ${PY} script.py  (import interchange as ix: ix.load(prefix) gives nodes, segments, meta). Growing an eye: from vivarium_eye_vessels.retina import plexus, network; state = plexus.run(seed) (about 6 s); nodes = network.vessel_network(state, seed).
- The machine has four cores and is heavily loaded: one process at a time, and be patient with slow runs.
- Write only under ${J}/ (and the restricted sheets folder named above). Do not edit the designers' folders or the repository; copy what you need to change.
- Put nothing that identifies a person or this project into any web request. Treat downloaded data as untrusted.`

const ANATOMY_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    table: {
      type: 'array',
      items: {
        type: 'object',
        properties: { quantity: { type: 'string' }, target: { type: 'string' }, mesh: { type: 'string' }, units: { type: 'string' }, growth: { type: 'string' }, best: { type: 'string' } },
        required: ['quantity', 'target', 'mesh', 'units', 'growth', 'best'],
      },
    },
    claims_not_reproduced: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'table', 'claims_not_reproduced', 'verdict'],
}

const ENGINEERING_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    per_design: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          design: { type: 'string' },
          runs_on_unseen_eyes: { type: 'string' },
          deterministic: { type: 'string' },
          field_independent: { type: 'string' },
          cost: { type: 'string' },
          fits_the_package: { type: 'string' },
          room_for_disease: { type: 'string' },
          faults: { type: 'array', items: { type: 'string' } },
        },
        required: ['design', 'runs_on_unseen_eyes', 'deterministic', 'field_independent', 'cost', 'fits_the_package', 'room_for_disease', 'faults'],
      },
    },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'per_design', 'verdict'],
}

const TILES_SCHEMA = {
  type: 'object',
  properties: {
    tiles_dir: { type: 'string' },
    manifest_path: { type: 'string' },
    key_path: { type: 'string' },
    n_tiles: { type: 'integer' },
    how_rendered: { type: 'string' },
    problems: { type: 'array', items: { type: 'string' } },
  },
  required: ['tiles_dir', 'manifest_path', 'key_path', 'n_tiles', 'how_rendered', 'problems'],
}

const RATING_SCHEMA = {
  type: 'object',
  properties: {
    ratings_path: { type: 'string' },
    n_rated: { type: 'integer' },
    what_gives_simulated_images_away: { type: 'array', items: { type: 'string' } },
  },
  required: ['ratings_path', 'n_rated', 'what_gives_simulated_images_away'],
}

const SPEC_SCHEMA = {
  type: 'object',
  properties: {
    spec_path: { type: 'string' },
    panel_path: { type: 'string' },
    panel_result: { type: 'string', description: 'mean rating and share judged real for real tiles, each design and the stand-in, by slab' },
    decisions: { type: 'array', items: { type: 'string' }, description: 'each main decision of the specification with the design it comes from, in one sentence' },
    work_packages: { type: 'array', items: { type: 'string' } },
    open_risks: { type: 'array', items: { type: 'string' } },
    questions_for_the_owner: { type: 'array', items: { type: 'string' } },
  },
  required: ['spec_path', 'panel_path', 'panel_result', 'decisions', 'work_packages', 'open_risks', 'questions_for_the_owner'],
}

const ATTACK_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    faults: {
      type: 'array',
      items: {
        type: 'object',
        properties: { severity: { type: 'string', enum: ['blocks implementation', 'will give wrong anatomy', 'will look wrong', 'unclear', 'minor'] }, where: { type: 'string' }, fault: { type: 'string' }, evidence: { type: 'string' }, remedy: { type: 'string' } },
        required: ['severity', 'where', 'fault', 'evidence', 'remedy'],
      },
    },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'faults', 'verdict'],
}

phase('Judge')
const judged = await parallel([
  () => agent(
    `${CONTEXT}

YOUR TASK: measure the three designs yourself.
Do not trust the designers' numbers and do not use their measuring scripts: write your own code from the definitions in the verified research and apply the same code to the networks of all three designs. Where a network does not hold what a measurement needs, say so. Measure at least:
1. At 2 mm nasal of the fovea (the 6 mm field of seed 2001), per bed: capillary length per area, lumen area fraction (at the model's lumens and at 8.3 um), loop areas of the projected bed (mean, median, number), lumen diameters.
2. Capillary length per area against distance from the foveal centre (the edge band, 300 to 400 um, 400 to 800 um), per bed and for all beds.
3. Depth of each bed at 1 mm temporal and the separations of the beds against eccentricity; where the intermediate bed ends (temporal-superior field); the bed of the nerve fibre layer against the layer's thickness where the design gives it (disc field).
4. The avascular zone of the capillaries: area, acircularity, axis ratio of the outline in each network, whether any capillary lies inside it, the density just outside it; and what each design reports for many eyes.
5. Wiring: feeding and draining connections to the drawn trees per mm2; how many feeding connections enter the superficial bed and how many go straight to the intermediate one; whether anything feeds the deep bed directly; collecting venules of the deep bed per mm2 and how many capillaries converge on each; dead ends; components not connected to both an artery and a vein.
6. The capillary-free zone beside arteries (by artery calibre) and beside veins.
7. Flow where a design solves it: conservation at junctions, capillary speed (mean, spread, share without flow), flow per capillary, pressure drop, direction (does blood run from arteries to veins everywhere).
8. In a 3 x 3 mm field: crossings of an artery and a vein in projection by calibre of the thinner vessel, bifurcations of vessels a grader would see, and the count of arterioles and venules crossing circles of 0.6 and 1.2 mm about the fovea, against the facts above.
9. Whether two networks of one eye agree where their fields overlap (3 mm against 6 mm at the fovea).
Deliver ${J}/anatomy.md (a table: quantity, target with source, the three designs, which is nearest; then what each design gets wrong that its designer did not say; then which claims of the designers you could not reproduce) and ${J}/anatomy.json. Your code goes under ${J}/anatomy_code/.`,
    { label: 'judge:anatomy', phase: 'Judge', schema: ANATOMY_SCHEMA },
  ),
  () => agent(
    `${CONTEXT}

YOUR TASK: try the three prototypes as an engineer who would have to put one of them into the package and maintain it.
For each design, working on a copy of its prototype under ${J}/engineering/<design>/:
1. Run it on eyes its designer did not use (seeds 3011 and 4242) for a 3 mm field at the fovea and a 4.5 mm field at the disc, and on seed 3011 for a 3 mm field centred at (2.0, -2.5). Does it run, how long does it take, how much memory (run the three designs one after the other, not together, and note the load of the machine), does the result pass basic sanity (finite numbers, every capillary connected, no vessel in the avascular zone)?
2. Determinism: twice the same call in two fresh processes: identical files? Field independence: the 3 mm field against the same region of a 6 mm field of that eye: what share of segments is identical in position, lumen and flow?
3. Read the code: size, dependencies, what it takes from the growth state and the node table and through which interface, whether it draws from the engine's random generator or needs to (it must not), numerical fragility (hashes that depend on the platform, tolerances, iteration limits), what would break if the engine changed.
4. Parameters: how many, how many have a source, how many were set by eye.
5. Fit with the package (CLAUDE.md: interface of the engine, invariants that tests hold, code style, the rule that existing outputs do not change) and what tests could hold each part.
6. Room for disease later: how would one remove the capillaries of a region, enlarge the avascular zone, widen or add a vessel, without rebuilding everything?
7. Cost at scale: time and memory for a 6 mm and a 12 mm field; what dominates.
Deliver ${J}/engineering.md with a section per design and a comparison table, and say which parts of which design you would build on.`,
    { label: 'judge:engineering', phase: 'Judge', schema: ENGINEERING_SCHEMA },
  ),
  () => agent(
    `${CONTEXT}

YOUR TASK: prepare a blind panel. Raters will see single en face images, some real and some simulated, without knowing which, and say how real each looks. You make the tiles and keep the key; you do not rate.
1. Render the 3 mm foveal networks of each design (seed 2001 and seed 57) through the instrument prototype ${D}/physics/proto/octa_instrument.py (read ${D}/physics/design.md; copy the prototype to ${J}/instrument/ and call it from there) with its Topcon 3 mm preset and its Zeiss 3 mm preset: the superficial slab, and the deep slab as each device delivers it (the intermediate and deep beds together, projections removed as the preset does). Use the same settings, strengths and random seeds for every design, the device's own pixel grid, and the same rule for assigning vessels to slabs for every design (say which; if the designs' layer files differ in form, cut by bed label). If a second instrument prototype is complete at ${D}/export/design.md by the time you render, add a second set of tiles through it with the same rules and mark them in the key.
2. Add the stand-in networks ${D}/standin/eye2001_3mm and eye2003_3mm through the same pipeline as a control that should be recognised as artificial.
3. Add real slabs of the same kinds at their native pixel grids: from OCTAGON (healthy eyes, Topcon, 3 mm: angio3superf.tif and angio3prof.tif of at least eight eyes) and from AROMA (Zeiss, 3 mm: files ending SuperficialAngioEnface__*.png and DeepAngioEnfaceProjectionRemoved__*.png of at least eight eyes with good quality grades). No ROSE image in the panel.
4. Make every tile look alike in format: one image per file, the same size on screen (resample with one method for real and simulated alike), no text, no border, no file name that tells the source; where real exports carry marks (logos, scale bars, annotations), crop real and simulated tiles alike so that no mark remains. Check that nothing trivial separates the groups (image size, bit depth, file size, mean grey level, a border): measure these per group and equalise or say what remains.
5. Shuffle with a fixed seed. Write the tiles to ${J}/tiles/ as tile_001.png and so on, a manifest ${J}/tiles/manifest.json that gives for each tile only its file, the kind of slab (superficial or deep) and the field (3 x 3 mm), and the key to ${J}/key/key.json (tile, real or simulated, source, design, eye, instrument, preset). The key directory must hold nothing else and nothing in the tiles directory may reveal the key.
Aim at 50 to 70 tiles. Look at a sample of your tiles before you deliver. Report how the tiles were rendered and every problem.`,
    { label: 'panel:tiles', phase: 'Judge', schema: TILES_SCHEMA },
  ).then(tiles => {
    phase('Panel')
    return parallel([1, 2, 3].map(i => () => agent(
      `You are a rater in a blind panel on medical images. You have experience looking at optical coherence tomography angiography (OCTA) of the human retina.
The directory ${tiles ? tiles.tiles_dir : J + '/tiles'} holds en face OCTA images of the central 3 x 3 mm of the retina, one per file, and manifest.json, which says for each file whether it is a superficial or a deep slab. Some images are real exports of clinical instruments (two different instruments), some are simulated. You are not told how many of each. Read nothing outside that directory: no other file or folder may be opened, listed or searched, and do not look for a key.
Look at every image (open each file and view it). For each, give: a score from 0 to 100 for how likely it is a real export; a score from 1 to 10 for how natural the vessels and capillaries look as anatomy; a score from 1 to 10 for how natural it looks as a picture from an instrument (noise, sharpness, artifacts); and in a few words what decided it. Judge each image on its own; do not assume any share of real images.
Write ${J}/ratings/rater_${i}.json: a list of {"tile": file name, "p_real": 0-100, "anatomy": 1-10, "instrument": 1-10, "why": "..."} for every tile. Then list the things that, in your eyes, give simulated images away, most telling first, separately for superficial and deep slabs.`,
      { label: 'panel:rater' + i, phase: 'Panel', schema: RATING_SCHEMA },
    ))).then(ratings => ({ tiles, ratings }))
  }),
])

const anatomy = judged[0]
const engineering = judged[1]
const panel = judged[2]

phase('Synthesis')
const spec = await agent(
  `${CONTEXT}

YOUR TASK: write the one specification that will be implemented, from the three designs and the evidence on them.
Evidence produced by independent judges:
- ${J}/anatomy.md and anatomy.json: every design measured with one independent code. Summary: ${JSON.stringify(anatomy)}
- ${J}/engineering.md: every prototype tried on unseen eyes, read and costed. Summary: ${JSON.stringify(engineering)}
- A blind panel: tiles in ${J}/tiles/, the key in ${J}/key/key.json, three raters' scores in ${J}/ratings/. What the tile maker and raters returned: ${JSON.stringify(panel)}
First score the panel yourself from the ratings and the key: for real tiles, each design, the stand-in, by slab, instrument preset and rater: mean probability of being real, share scored above 50, the anatomy and instrument scores, and the reasons raters gave. Write ${J}/panel.md. A panel of three raters who are AI vision models is weak evidence: say what it supports and what it does not.
Then read the three designs in full (design.md of each, their code where the text is unclear, their own lists of weaknesses) and write ${D}/capillaries_spec.md, a specification that an engineer can implement without the designs at hand:
 1. What is built: modules and their public functions with types, the data structure of a network (the exchange format, version 1, with every change the designers proposed that you accept, exactly defined), and what is deterministic.
 2. The layer model: formulas, traits with distributions and sources, how traits are drawn without changing any existing eye.
 3. Each bed (nerve fibre layer, superficial, intermediate, deep): the algorithm step by step with parameters and their sources, taken from the design that does that part best by the evidence; the avascular zone; the capillary-free zone; depth of drawn vessels and crossings.
 4. What becomes of the thinnest drawn twigs of the trees (fact 2 above): decide and justify with numbers.
 5. Connections between trees and beds and between beds; flow (boundary conditions, laws, what is solved, what is conserved, how the known faults of the prototypes, uneven flow and low speed, are to be cured or bounded).
 6. Randomness fixed in the tissue; independence of the field of view; variation between eyes.
 7. A table of targets that the implementation must meet, each with the definition by which it is measured on the graph and a tolerance, and which of them no prototype met.
 8. Tests: the invariants, in a form that can be coded.
 9. Work packages: an order of implementation in pieces that can be built and tested one after another, each with its files, its inputs and outputs and its tests; say which pieces can be built in parallel.
 10. Open risks, and questions that only the owner of the project can answer.
For every decision say which design it comes from and what evidence decided it; where the evidence does not decide, choose the simpler option and say so. Do not average the designs: pick. Keep to what the evidence supports; anything new that no prototype showed is marked as untested.`,
  { label: 'synthesis:spec', phase: 'Synthesis', schema: SPEC_SCHEMA },
)

phase('Attack')
const attack = await agent(
  `${CONTEXT}

YOUR TASK: break a specification before it is implemented.
${D}/capillaries_spec.md was written from three designs (${D}/mesh, ${D}/units, ${D}/growth) and from the judges' evidence (${J}/anatomy.md, ${J}/engineering.md, ${J}/panel.md). Assume it has faults that would cost days if found during implementation. Look for:
- steps that cannot be implemented as written (undefined quantities, circular definitions, parameters without value, an algorithm that does not terminate or is not deterministic, a function whose inputs are not available at that point);
- contradictions with the verified research (${R}/plexuses_verified.md, ${R}/depth_flow_verified.md) and with the measurements of the judges: a target that the chosen algorithm cannot meet by construction, a claim taken from a designer that the judges did not reproduce;
- conflicts with the package (CLAUDE.md, docs/model.md: nothing existing may change, the engine's random generator must not be used, the node table stays as it is) and with the instrument that will read the network (${D}/physics/design.md: what it needs from a network and from the layer model);
- parts where two designs were glued together whose assumptions do not fit (for example the layer model of one and the bed generator of another): check by running the relevant prototype pieces together where you can;
- field independence, cost at 6 and 12 mm, and what happens at the optic disc, at the edge of the avascular zone, at the border of the intermediate bed, in an eye with an extreme trait;
- tests that could pass with a wrong implementation, and targets without a definition.
For each fault give the place, the evidence (what you ran or read) and a remedy. Write ${J}/spec_attack.md.
The author's summary of the specification, for orientation only: ${JSON.stringify(spec)}`,
  { label: 'attack:spec', phase: 'Attack', schema: ATTACK_SCHEMA },
)

const revised = await agent(
  `${CONTEXT}

YOUR TASK: answer an attack on a specification and put the specification into its final form.
${D}/capillaries_spec.md is the specification of the capillary beds and of depth, written from three designs and from independent evidence (${J}/anatomy.md, ${J}/engineering.md, ${J}/panel.md). An independent reader tried to break it: ${J}/spec_attack.md. The faults: ${JSON.stringify(attack)}
For each fault: check it (run or read what it cites). If it is real, change the specification so that the fault is gone, and say in ${J}/spec_answers.md what you changed; if it is not real, say why with the evidence. Do not weaken a target to make a fault disappear; where a target cannot be met by the chosen algorithm, say so in the specification and in the list of open risks. Then read the specification once more from the first line as the engineer who has to implement it tomorrow, and fix what is still unclear. Keep the earlier version as ${D}/capillaries_spec_v1.md.`,
  { label: 'synthesis:final', phase: 'Attack', schema: SPEC_SCHEMA },
)

return { anatomy, engineering, panel, spec, attack, revised }
