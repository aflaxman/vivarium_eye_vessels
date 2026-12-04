export const meta = {
  name: 'round3-combined-pattern',
  description: 'Round 3 of the capillary pattern: one combined prototype built from the three round 2 designs and the rules of the specification, measured by an independent judge, refined, and measured again',
  phases: [
    { title: 'Build', detail: 'the combined prototype: rules and wiring first, then anatomy and flow' },
    { title: 'Judge', detail: 'independent measurement with the code of the round 2 judge, every rule test again' },
    { title: 'Refine', detail: 'repair what the judge found; then the look, through the common renderer beside real pictures' },
    { title: 'Judge again', detail: 'the same measurement on the refined prototype, and matched picture measures' },
  ],
}

const N = args.scratch
const D = N + '/octa/design'
const R2 = N + '/octa/round2'
const R3 = N + '/octa/round3'
const C = R3 + '/combined'
const JA = R2 + '/judging/anatomy'
const PIN = N + '/wt/engine_pin'
const PY = 'PYTHONPATH=' + PIN + '/src:' + D + '/kit SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 /opt/vev/bin/python'
const NOTES = args.notes ? '\nNOTES FROM THE COORDINATOR (newer than everything above; where they differ, the notes hold)\n' + args.notes + '\n' : ''

const CONTEXT = `THE PROJECT
A Python package simulates the development of the blood vessels of the healthy human retina: for one eye (one seed) the arteriole tree and the venule tree in one plane, with calibers down to about 8 um. It is being extended with the capillary beds, the depth of every vessel and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images with exact labels can pre-train machine-learning algorithms. The aim of this stage: healthy eyes, realistic enough for that use.

WHERE THINGS STAND
- The capillary specification is ${D}/capillaries_spec.md (final, version 2). Its frame stands: the layer model and the avascular zone (section 2), the depth of drawn vessels (3.4), the thinnest drawn twigs (4), places, pathways, ties, lumens and flow (5), randomness fixed in the tissue and independence of the field (6), the targets (7) and tests (8). Its pattern of a bed (3.1, 3.2) is a honeycomb, which it names as its largest open risk. Its rules were run in a test rig (${D}/judging/attack_work/speclib.py and ${D}/judging/answer_work/rig2.py: single beds, straight capillaries, ideal ties), and the rig meets targets that no prototype met: a superficial bed that holds together (H5: 0.98 to 0.996), an empty zone beside arteries and none beside veins (I1, I4), flow just inside its tolerances (F4, F5). ${D}/judging/READ_FIRST_note_for_synthesis.md argues that the superficial and the intermediate bed have to be three-dimensional (capillaries at different depths that cross in projection without joining) to meet projected length and loop area with fewer junctions and a more even flow.
- Round 2 replaced only the pattern, in three prototypes that start from round 1's prototype "units" (${D}/units) and not from the rig: ${R2}/lobules (long capillaries laid first, junctions second; stems with ribs in the deep bed), ${R2}/sprouts (tips that grow by local rules from seeds on a lattice fixed in the tissue, fuse, branch and regress), ${R2}/fitted (each bed the foam between line-shaped islands of tissue, with drawn vessels as seams). Each folder: design.md, proto/ with a README, networks/ (seeds 6001 to 6008 at 3 mm, 6001 at 6 mm), sheets/, measured.json, log.md.
- An independent judge measured all three with one code and tested the rules: ${JA}/report.md (read it in full: section 0, the table, section 3 on the rules, the faults per design; summary in ${R2}/judging/part1_anatomy.json; the code with its self-tests in ${JA}/code, README.md first). No design can be taken as it is.
  sprouts: the only design that is the same tissue in every field the judge built (ten eyes, fields with other centres, the margin too; measured reach 0.78 mm inside the 1.0 mm it builds), the only one whose superficial capillaries run from artery to vein (cos^2 0.63), next to no crossings. Faults: 36 vessels per field on no way from an artery to a vein and parts joined to veins only; the superficial bed in pieces (0.69 of its length in the largest part, 0.95 asked); the zone beside arteries leaks; a band of capillaries round the fovea behind the ring; intermediate and deep loops half as large again as published; the two deeper beds begin late near the fovea.
  lobules: best loops, the emptiest zone beside arteries, the longest vessels that run on, the order towards the deep venules that holds farthest. Faults: not a function of the tissue (rules that take pathways and strands in order; no reach can be stated); 769 crossings of two capillaries of one bed at one depth without a junction per field; 13 twig tips per field with nothing at the tip; a fence of capillaries at the edge of the zone beside arteries.
  fitted: the same tissue in the field proper (its margin needs one constant), next to no vessel without a way, the widest zone beside arteries, cheapest. Faults: the same lane beside veins and twigs, where there should be none; between the lanes a mesh half as dense again; the superficial bed in pieces (0.55); no vessel runs on through a junction; 0.11 junctions of four or more; 297 crossings.
  All three meet length per area in each bed, the length between junctions, the collecting venules and the zone area. None has the capillary-free zone beside arteries at its published width (8 to 23 um a side against 36 to 39). Flow by the judge's solve: mean red-cell speed 1.08 / 0.94 / 0.71 mm/s (published 1.0 to 1.6), none even (SD over mean 0.9 to 1.4 against at most 0.90 to 0.95; 7 to 13 % of the length nearly at rest against at most 6 %); sprouts needs 58 mmHg at the arterial roots where the tree has 46. The intermediate bed of every design is as dense and as drained as published and has no order round the deep venules, which is right; what it lacks is its third dimension: published as the bed with the most vessels out of the plane and the fewest closed loops in it, it is a flat closed net in all three.
- The instrument: specification final (${D}/instrument_spec.md). A renderer on its core chain exists; a fixed copy for this round is ${R3}/render_v1/ (README.md says how to call it; forms "all" = every capillary and "loss" = after a stand-in loss; devices angiovue_3mm, triton_3mm, plex_3mm; 40 to 50 s per eye and device). Its sheets of round 2 (${R2}/judging/render/sheets/) show what gives every design away: in the deep slab a clean net of closed polygons on black where real slabs show dotted fans in a haze; in the superficial slab many thin straight vessels aimed at the fovea.
- Two side experiments, both one agent's work and not verified yet. ${N}/octa/continuity/ (real/report.md): the open look of a real superficial slab is first where an export puts its capillaries against its white and second speckle along a line, not missing capillaries; hand tracings close the net themselves; in the deep slab the fault is in kind. Its measures (real/code: closed cells against the cut, free ends, a tracer) apply to real and rendered pictures. ${N}/octa/twigs/ (log.md; report.md when it exists): the straight vessels aimed at the fovea are mostly drawn vessels of 15 um and more, which belong to the trees and not to a pattern; and an even bed lets thin vessels stand out (the spread of a real bed is 0.078 of the wide-vessel level, fitted's 0.055). Its counter (twigs/code) counts vessels that stand out on circles about the fovea.
${NOTES}
WHAT THIS ROUND BUILDS
One prototype, "combined", under ${C}/: the pattern that goes into the package unless a later judging says otherwise. It will be judged beside the three designs and round 1's units through one renderer, by blind panels and by a pre-training test, so its prototype has to build any eye.

RULES OF EVIDENCE
- No composite realism score. Each quantity by itself, real or target beside simulated.
- Test parts stay unseen by everything that shapes the simulator: Giarratano's traced regions 1 to 30 may be looked at and measured (31 to 55 never: name the regions in every script, no wildcard); of ROSE-1 only the training folders, numbers only; OCTA-500 not at all. OCTAGON, AROMA and the reference figures are in no test. The ROSE data under ${N}/octa/restricted are restricted (its README.txt): no ROSE image in any sheet outside ${N}/octa/restricted/_sheets/.
- A number of a generator that was set on data is listed with what it was set on.
- When you pass on what a colleague found and nobody checked, say that it is unverified.

TOOLS AND RULES
- Python: ${PY} script.py  (import interchange as ix: ix.load(prefix) gives nodes, segments, meta). The prototypes run on this pinned copy of the engine (${PIN}/src). Growing an eye: from vivarium_eye_vessels.retina import plexus; state = plexus.run(seed) (about 6 s). The prototypes cache grown eyes beside themselves (a module-level CACHE path in grow.py): point it into your own folder.
- Real pictures on disk: ${N}/octa/data/inventory_checked.md says what each set is: OCTAGON (Topcon Triton, healthy eyes, 3 mm), AROMA (Zeiss PLEX Elite, 3 mm, quality grades), Giarratano (AngioVue superficial regions of 91 x 91 px with every visible vessel traced by hand). Verified research on the beds: ${N}/octa/research/plexuses_verified.md, depth_flow_verified.md.
- The machine has four cores and 15 GB of memory that other jobs share, and it restarted once under load: one process at a time, one thread, no parallel pools, any process under about 2 GB, every queue resumable, nothing heavy while the load average (uptime) is above 4.
- Disk is short (about 10 GB free for everything): a 3 mm network is about 12 MB; keep the delivered networks and delete what you build for tests when it is measured; say how much your folder holds.
- Write only under ${R3}/. Do not edit the designers' folders, the judge's folder, the specifications or the repository; copy what you need to change.
- Keep a running log (log.md in your folder) of every hypothesis, what you ran and what came out, with the time of the clock (date -u) at every entry.
- Evidence that arrives after this task was written is put into ${R3}/ as files named NOTE_FROM_THE_COORDINATOR_<time>.md: look for them when you start and again about every hour, and say in your log that you read them.
- Put nothing that identifies a person or this project into any web request.`

const REQUIREMENTS = `WHAT THE PROTOTYPE MUST DO. The identifiers are those of section 7 of the specification; the numbers in brackets are the judge's for sprouts / lobules / fitted where they help.
A. Rules. A prototype that breaks one of these is not delivered; if one cannot be kept, say so plainly and stop there rather than hide it.
 A1. The same tissue in every field: no piece, lumen or label differs between two fields of one eye where they overlap, the field proper and the saved margin alike, for a field with the same centre (3 mm in 6 mm), another centre (4 mm about (0.5, 0)) and an odd one (3 mm about (0.137, -0.291)), in the eyes 6001 to 6008 and two eyes nobody has built. The judge's tests: ${JA}/code/same_tissue.py and the queue_same_shifted.sh, queue_odd_field.sh beside it.
 A2. Randomness fixed in the tissue: every choice a hash of whole numbers that name something the tissue has; no generator with state; nothing that depends on the order in which things are handled (lobules' fault); the same bytes from two fresh processes with different PYTHONHASHSEED.
 A3. A bounded reach, stated, measured by building with a smaller halo, and built with room to spare beyond what is saved (fitted's fault: built 0.3 mm, needed 0.57).
 A4. Joined to both sides: no blind end, no island, no part joined to arteries only or veins only, at most one vessel per field on no way from a drawn artery to a drawn vein (36 / 1.6 / 0.5), no tip of a drawn twig with nothing at it (- / 12.8 / 8). By a rule with a bounded reach: a removal that looks at the whole built box is not one unless you show that the field proper never changes with the box.
 A5. Cost: a 3 mm field in at most 20 s and 1 GB, a 6 mm field in at most 60 s and 2 GB, on this shared machine.
B. Wiring and anatomy. Meet each or state the miss with its number.
 B1. H5: at least 0.95 of the length of the superficial bed in its largest connected part (0.69 / - / 0.55; the rig 0.98). Drawn vessels must not cut the bed into compartments.
 B2. Two capillaries of one bed that cross at one depth join: at most 10 crossings without a junction per 3 mm field (6.5 / 769 / 297). Capillaries of one bed at different depths inside the thickness the layer model gives the bed may cross in projection without joining; their lumens must then not overlap in depth.
 B3. The capillary-free zone: beside arteries of 20 to 70 um at most 0.10 of the plateau within 20 um of the wall (I1) and a width of 25 to 45 um a side by the specification's measure (published 36 to 39; 10 to 14 / 8 to 13 / 16 to 23), without a fence of capillaries at its edge; beside veins and beside pathway vessels no zone (I3, I4: half of the plateau within 5 um).
 B4. Length per area of each bed at 2 mm nasal within 12 % (A1; all designs meet it) and the profile from the fovea out (beds 1 and 2 together at 300 to 400 um: 35 mm/mm2 +- 20 %; sprouts 26).
 B5. Loop areas wall to wall by the judge's padded raster within 25 % of 3,954 / 5,424 / 6,867 um2 for the superficial, intermediate and deep bed (sprouts 3,559 / 8,001 / 9,868).
 B6. Lumen 6.5 +- 0.4 um with an SD of 0.9 +- 0.3 within a window (A5); at most 0.10 junctions of four or more over all junctions (A6); length over chord at least 1.10 (A7); a capillary between two junctions between 40 and 230 um long.
 B7. The avascular zone: no vessel deeper than 3 um inside the declared outline (D3; 11 / 0.1 / 16 um), the zone of the graph within 5 % of the declared outline, also for the smallest and the largest zone of the unseen eyes, the terminal ring one closed chain in every eye (D6). Behind the ring: measure on Giarratano's tracings 1 to 30 how thin vessels run relative to the radius within 100 um and within 300 um of the zone with ONE code (the two designers' codes gave 0.30 and 0.39 to 0.46 for the same regions) and hold the network to that: neither a band round the fovea (sprouts 0.32 to 0.38) nor spokes on the ring (lobules 0.57 to 0.66) unless the tracings show it.
 B8. The superficial bed: capillaries run from artery to vein (keep sprouts' 0.63); vessels run on through junctions (a random place lies on a vessel of about 230 um in lobules, 181 in sprouts, 100 in fitted); neighbouring capillaries tend to be parallel (rows).
 B9. The deep bed: collecting venules per mm2 and their lumen as now (all meet them); capillaries that converge on each venule with an order that holds as far out as lobules'; the number of star-shaped centres that a deep slab shows per mm2 nearer the real one (the sprouts designer counted 26 against 39 in real slabs: measure it again yourself on OCTAGON and AROMA).
 B10. The intermediate bed: keep its density and its venules; give it its third dimension. Find in the verified research what is published on how far it leaves its plane and how few closed loops it has, turn that into two numbers, and meet them (now: inclination 7 to 9 degrees, closed over 0.96 to 1.00 of the window).
C. Flow, by the solver and the boundary conditions of section 5.4 of the specification (the judge's ${JA}/code/flow_solve.py; your builder writes it with flow=True as the round 2 prototypes do):
 C1. F3: mean red-cell speed within 0.75 mm of the fovea 1.0 to 1.6 mm/s and 19.9 pL/s +- 25 % per capillary. F4: SD over mean of the speed per vessel at most 0.90 / 0.90 / 0.95 by bed. F5: at most 6 % of the length of a bed below a tenth of its mean speed. F6: deep over upper beds 0.7 +- 0.15. F8: at most 1 % of the places where the bed meets a vein give blood to the bed.
 C2. F7: the pressure the solve needs at the arterial roots is reported beside what the tree has (46 mmHg; sprouts needs 58, lobules 63).
 C3. A lumen is a function of the tissue: it must not come from a solve of one field (round 1's fault: a third of the lumens of a place differed between two fields).`

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    design_path: { type: 'string' },
    summary: { type: 'string', description: 'the pattern of each bed and of the ring in plain words' },
    taken_from: { type: 'array', items: { type: 'string' }, description: 'what comes from sprouts, lobules, fitted, the rig of the specification, and what is new' },
    requirements: {
      type: 'array',
      items: {
        type: 'object',
        properties: { id: { type: 'string' }, target: { type: 'string' }, mine: { type: 'string' }, by_whose_code: { type: 'string' }, verdict: { type: 'string', enum: ['meets', 'near', 'misses', 'not measured'] } },
        required: ['id', 'target', 'mine', 'by_whose_code', 'verdict'],
      },
    },
    networks: { type: 'array', items: { type: 'string' } },
    sheets: { type: 'array', items: { type: 'string' } },
    set_on_data: { type: 'array', items: { type: 'string' }, description: 'each number of the generator that was set on data, and on what' },
    still_gives_it_away: { type: 'array', items: { type: 'string' } },
    not_done: { type: 'array', items: { type: 'string' } },
    cost: { type: 'string' },
  },
  required: ['design_path', 'summary', 'taken_from', 'requirements', 'networks', 'sheets', 'set_on_data', 'still_gives_it_away', 'not_done', 'cost'],
}

const JUDGE_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    rules: { type: 'array', items: { type: 'object', properties: { rule: { type: 'string' }, result: { type: 'string' }, kept: { type: 'boolean' } }, required: ['rule', 'result', 'kept'] } },
    table: {
      type: 'array',
      items: {
        type: 'object',
        properties: { quantity: { type: 'string' }, target_or_real: { type: 'string' }, combined: { type: 'string' }, sprouts: { type: 'string' }, lobules: { type: 'string' }, fitted: { type: 'string' }, verdict: { type: 'string', enum: ['inside the target', 'near', 'outside', 'no target'] } },
        required: ['quantity', 'target_or_real', 'combined', 'sprouts', 'lobules', 'fitted', 'verdict'],
      },
    },
    faults_of_round2_repaired: { type: 'array', items: { type: 'string' } },
    faults_left_or_new: { type: 'array', items: { type: 'string' }, description: 'most serious first, each with its number and where in the code or the design it comes from' },
    claims_not_reproduced: { type: 'array', items: { type: 'string' } },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'rules', 'table', 'faults_of_round2_repaired', 'faults_left_or_new', 'claims_not_reproduced', 'verdict'],
}

const PICTURE_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    rules: JUDGE_SCHEMA.properties.rules,
    table: JUDGE_SCHEMA.properties.table,
    pictures: {
      type: 'array',
      items: {
        type: 'object',
        properties: { quantity: { type: 'string' }, slab_and_device: { type: 'string' }, real: { type: 'string' }, combined: { type: 'string' }, best_of_round2: { type: 'string' }, verdict: { type: 'string', enum: ['inside the real spread', 'near', 'outside', 'all sources miss alike'] } },
        required: ['quantity', 'slab_and_device', 'real', 'combined', 'best_of_round2', 'verdict'],
      },
    },
    faults_of_round2_repaired: { type: 'array', items: { type: 'string' } },
    faults_left_or_new: { type: 'array', items: { type: 'string' } },
    still_gives_it_away: { type: 'array', items: { type: 'string' }, description: 'in the pictures, most telling first, and whether it lies in the pattern, in the trees or in the renderer' },
    claims_not_reproduced: { type: 'array', items: { type: 'string' } },
    fit_for_the_judging: { type: 'string', enum: ['yes', 'yes, with the faults named', 'no'] },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'rules', 'table', 'pictures', 'faults_of_round2_repaired', 'faults_left_or_new', 'still_gives_it_away', 'claims_not_reproduced', 'fit_for_the_judging', 'verdict'],
}

const judgeTask = (folder, extra) => `Do not trust the builder's numbers and do not use the builder's measuring scripts. The code of the round 2 judge (${JA}/code, README.md, with self-tests; copy it into your folder and extend the copy) is to be applied unchanged in its definitions, so that every number stands beside the three designs' numbers of ${JA}/report.md; where you find a fault in that code, fix it in your copy, say so, and say which of the round 2 numbers it would change. Write under ${folder}/.
1. The rules, by running the prototype yourself (one process at a time): the same tissue in two fields, field proper and saved margin, for a concentric, a shifted and an odd field, on the eyes 6001 to 6008 and on 6101 and 6102; the same bytes from two fresh processes with different PYTHONHASHSEED; the code read for generators with state and for rules that depend on an order; reach, by building with a smaller halo; joined to both sides (ways from artery to vein by the graph and by the flow solve, parts joined to one side, blind ends, islands, twig tips with nothing); unseen eyes 6101 to 6104 (one small and one large avascular zone among them); cost and peak memory at 3 and 6 mm; whether a number of the generator leans on a test part (design.md, log.md and every script that opens tracings or pictures).
2. Every row of the round 2 table for the eight eyes at 3 mm and eye 6001 at 6 mm: length per area by bed and its profile from the fovea, lumens, loop areas by both rules, the length and bending of a capillary between junctions, vessels followed through junctions, junction degrees and angles, directions relative to artery and vein and to the fovea, rows, the avascular zone and its ring, the deep bed and its collecting venules, the capillary-free zone beside arteries, veins and pathway vessels, the wiring (crossings at one depth, compartments), the third dimension of each bed (inclination, share of the window in closed loops, crossings in projection at different depths and whether lumens overlap there).
3. Flow of eye 6001 and of one more eye by the specification's solver and boundary conditions: the rows F3 to F8 of the specification, the pressure the solve needs at the arterial roots, and whether any lumen comes from a solve of a field.
${extra}
Deliver ${folder}/report.md and report.json: the rules; the table with the combined prototype beside sprouts, lobules and fitted (their numbers from the round 2 report) and the target; which faults of round 2 are repaired; which are left and which are new, most serious first, each with where it comes from; the builder's claims you could not reproduce; a verdict in plain words. No composite score.`

phase('Build')
const built = await agent(
  `${CONTEXT}

YOUR TASK: build the combined prototype, ${C}/.
Start from the design whose rules hold, sprouts: copy ${R2}/sprouts/proto and work on the copy. If, after reading the judge's report and the three designs in full (design.md, the code where the text is unclear, their own lists of what gives them away), you find a decisive reason to start elsewhere, do so and say why. Take from the others and from the rig of the specification what the judge found better or what the rig has shown to work: lobules' deep bed that converges on its venules and its vessels that run on, but by rules without an order; the seam of fitted beside arteries, and beside arteries only; the places, ties and the zone rule of sections 3.3 and 5 of the specification as the rig runs them; the third dimension that the note for the synthesis argues for. The trees are not yours to change: the node table of an eye, the cut of section 4 and the depth of drawn vessels stay as the round 2 prototypes have them.

${REQUIREMENTS}

HOW TO WORK
- Rules first (A), then wiring (B1 to B3), then the rest of B, then flow (C). After each step run the judge's own code on your networks (copy ${JA}/code; its README says how to build, measure and test a design; measure_net.py, r2wiring.py, r2zone.py, r2deep.py, r2free.py, r2fields.py, same_tissue.py, flow_solve.py) and write its numbers into your log beside the round 2 designs' numbers of the report. Your own measuring code may guide you; what you report is by the judge's code.
- Test the rules on eyes you did not tune on (6101 to 6104) before you call a rule kept.
- Look: render eye 6001 and one other eye through ${R3}/render_v1 (triton_3mm and plex_3mm, form "all", superficial and deep) beside a real OCTAGON and a real AROMA picture, and draw each bed alone as lines beside two of Giarratano's tracings from regions 1 to 30, at least twice during the work; write down what gives the picture away and whether it lies in your pattern. A colleague will work on the look after you; your part is that rules, wiring, anatomy and flow hold.
- You have about three hours. If time runs short, deliver what keeps the rules and say what of B and C is not done.
DELIVER under ${C}/: design.md (the algorithm of each bed and of the ring step by step, every parameter with its value and where it comes from, what was taken from which design or from the rig and what is new, which numbers were set on which data, what still gives it away); proto/ with README.txt (how to build a field of any eye, with and without flow) and make_networks.py; networks/ (seeds 6001 to 6008 as 3 mm fields at the fovea, 6001 as a 6 mm field, in the exchange format of round 2 with the layer file); sheets/; measured.json (the requirements A to C by the judge's code); log.md.`,
  { label: 'build:combined', phase: 'Build', schema: BUILD_SCHEMA },
)

phase('Judge')
const judgedA = await agent(
  `${CONTEXT}

YOUR TASK: measure the combined prototype yourself and test the rules it must keep.
A colleague built ${C}/ (design.md, proto/, networks/, measured.json, log.md). The builder's summary, for orientation only and not to be trusted: ${JSON.stringify(built)}
What the prototype was asked to do:
${REQUIREMENTS}

${judgeTask(R3 + '/judging/anatomy_a', '')}`,
  { label: 'judge:combined-a', phase: 'Judge', schema: JUDGE_SCHEMA },
)

phase('Refine')
const refined = await agent(
  `${CONTEXT}

YOUR TASK: repair the combined prototype where an independent judge found it wrong, then work on how it looks.
A colleague built ${C}/ (design.md, proto/, networks/, measured.json, log.md); an independent judge measured it: ${R3}/judging/anatomy_a/report.md. The builder's summary: ${JSON.stringify(built)}
The judge's findings: ${JSON.stringify(judgedA)}
What the prototype was asked to do:
${REQUIREMENTS}

Work in ${C}/ itself: keep the delivered state as ${C}/v1/ (a copy of design.md, proto/, measured.json; the v1 networks can be built again and need not be kept) and go on from it.
1. Repair. Take the judge's faults in their order. A rule of part A that does not hold comes before everything else. After each repair run the judge's code again (the copy under ${R3}/judging/anatomy_a/code holds any fix the judge made) and keep every rule test green: a repair that makes the pattern depend on the field, on an order or on a solve of one field is no repair.
2. The look, at least three rounds of look, compare, change. Render the eyes 6001 to 6004 through ${R3}/render_v1 (triton_3mm and plex_3mm, form "all" and form "loss", superficial and deep) and put them beside real pictures of the same device at the same scale (OCTAGON healthy eyes for Triton, AROMA scans graded good for PLEX Elite; no ROSE image), and each bed alone as a two-valued drawing beside Giarratano's tracings of regions 1 to 30 cut at 91 x 91 px. Say each round what gives the picture away, sort it into the pattern (yours to change), the trees (not yours: straight thin vessels aimed at the fovea, the calibres of drawn vessels) and the renderer (not yours: brightness, grain, the clean ground of the deep slab), and change the pattern where it is the pattern. What to look for first: in the deep slab, whether fans that converge on venules show when the intermediate bed lies in the same slab (Triton) and when it does not (PLEX Elite), and whether the bed between the fans is a net of closed polygons where real slabs are not; in the superficial slab, rows between artery and vein, the unevenness of the bed (real beds vary in density over a field; an even bed lets every thin vessel stand out), the ring round the zone (real rings have bays and notches; the network must stay closed).
3. Measures that apply to real and rendered pictures alike may guide you where they exist and were tested: ${N}/octa/continuity/real/code (closed cells against the cut, free ends, the tracer), ${N}/octa/twigs/code (vessels that stand out on circles about the fovea), ${D}/judging_instrument/measure_code/measures.py. Hold the prototype against real development pictures with them before and after your changes, beside sprouts as delivered in round 2.
4. Flow once more at the end (requirements C), since changes of the pattern move it.
You have about three hours. DELIVER ${C}/ in its final state: design.md brought up to date (with a section that says what changed since v1 and why), proto/, networks/ (6001 to 6008 at 3 mm, 6001 at 6 mm), sheets/ (the last round beside real pictures, and one sheet that shows the same eye in v1 and now), measured.json by the judge's code, log.md.`,
  { label: 'build:refine', phase: 'Refine', schema: BUILD_SCHEMA },
)

phase('Judge again')
const judgedB = await agent(
  `${CONTEXT}

YOUR TASK: measure the refined combined prototype, anatomy and pictures, before it goes into the judging beside the round 2 designs.
${C}/ was built by one colleague, measured by a judge (${R3}/judging/anatomy_a/report.md) and then repaired and refined by another colleague (design.md says what changed since v1). The refiner's summary, for orientation only and not to be trusted: ${JSON.stringify(refined)}
The first judge's findings: ${JSON.stringify(judgedA)}
What the prototype was asked to do:
${REQUIREMENTS}

${judgeTask(R3 + '/judging/anatomy_b', `4. Pictures, by measures that apply to real and rendered pictures alike and that are not the builders' own: render the eight eyes of the combined prototype and of sprouts, lobules and fitted as delivered in round 2 through ${R3}/render_v1 (triton_3mm and plex_3mm, form "all", superficial and deep) and measure them beside real pictures of the device (OCTAGON healthy eyes, AROMA scans graded good) with ${D}/judging_instrument/measure_code/measures.py, ${N}/octa/continuity/real/code and ${N}/octa/twigs/code: skeleton length, the share of the dark ground in closed cells as a curve against the cut, free ends, star-shaped centres or convergence in the deep slab and how density varies over a field, vessels that stand out and straight ones aimed at the fovea per circle, the raggedness of the zone's border. For each: real, combined, the best round 2 design, and whether all sources miss alike (then it says nothing about a pattern). Then look: one sheet per device with a real picture beside the combined prototype and each round 2 design for the same eye, both slabs (no ROSE image), and say what would give the combined prototype away first.
5. Say whether it is fit to go into the judging beside the three designs: every rule of part A kept on eyes the builders did not use, and nothing in wiring or anatomy worse than the best round 2 design without a reason.`)}`,
  { label: 'judge:combined-b', phase: 'Judge again', schema: PICTURE_SCHEMA },
)

return { built, judgedA, refined, judgedB }
