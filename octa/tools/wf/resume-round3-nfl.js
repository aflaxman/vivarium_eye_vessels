export const meta = {
  name: 'round3-nerve-fibre-bed',
  description: 'Round 3, third stage: the bed of the nerve fibre layer rebuilt by rule 3.6 of the capillary specification on the refined combined prototype, then measured by an independent judge',
  phases: [
    { title: 'Build', detail: 'rule 3.6 on a copy of the refined prototype; every rule test; the look' },
    { title: 'Judge', detail: 'independent: the rules again, the rows of the bed, lumens through lumens, flow, pictures at equal length of line' },
  ],
}

const ARGS = {
 "scratch": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad",
 "notes": "Written 22:06 UTC, 3 December; stamp your own log by the clock (date -u +%H:%M), not by this note.\n1. HOW MUCH OF THIS BED A MACULAR FIELD HOLDS IS THE FIRST THING TO GET RIGHT. Two independent measurements of today say the present bed (round 1's rule) is far too long near the macula: the measuring harness of the macular-vessel study (octa/macula/harness/start_table.md) finds 9.2 and 8.8 mm/mm2 of nerve fibre bed inside the superficial slab in the ring of 0.5 to 1.4 mm about the fovea of eye 6001, 'where the specification's own rule gives about 2'; and the judge of that study (octa/macula/judge/judge_answer.md, section 9) names 'a nerve fibre bed four times the specification's rule in eye 6001 (about half of what the candidates leave of the closed share over the real value in that eye)': without that bed the closed share at equal length of line on the AngioVue is 0.139 where the real pictures have 0.089 and the networks 0.20 to 0.30. So measure the bed's length by ring and by side in the 3 mm field before and after, hold it against what rule 2.2 and 3.6 give by themselves (compute that expectation from the layer model, do not take the 'about 2' on trust), and say which number of the rule sets it.\n2. THE DRAWN VESSELS WILL CHANGE UNDER YOU LATER. The same judge decided what the network draws of the eye's vessel table near the macula: a 'drawn table' (the design 'dissolve': vessels kept down to a cut that falls from 23.5 um to 15 um towards the fovea, short stems where thinner ones leave, nothing beyond). It is not in the refined prototype you build on. So write item 4 of rule 3.6 (a capillary ends 4 um before the wall of a drawn vessel whose lumen holds its depth) and item 7 (links, places on the nerve head) against the INTERFACE of the drawn vessels (pieces with ends, lumen, depth, kind), not against the prototype's present list of them, and say in design.md what the bed reads of the drawn vessels and nothing else.\n3. AN INSTRUMENT FOR PICTURE ROWS: the harness octa/macula/harness (README.md; ./py.sh measure.py PREFIX --quick: AngioVue 3 mm, one acquisition, rows at equal length of line and counts on circles, 50 to 70 s) measures a network of the exchange format; its probe 'no_nfl' is the network without this bed. Use it beside the second judge's picture measures; a difference between two columns of less than three times the SD of one acquisition (0.06 for the closed share at equal length) is nothing in quick mode. The instrument's numbers are being fitted again elsewhere: decide by courses, lengths and rows at equal length of line, never by how bright a thin vessel looks.\n4. THE MACHINE: four processors, about ten other jobs; queues of network trainings have priority (they run at nice 5). One computation at a time, always at nice 15, nothing that loads PyTorch. Under this load a 3 mm field takes 15 to 30 s to build. Write the log entry of each step before the next; a cut stage continues from its log.\n5. NOTES: look for octa/round3/nfl/NOTE_FROM_THE_COORDINATOR_<time>.md when you start and about every hour."
}

const N = ARGS.scratch
const D = N + '/octa/design'
const R2 = N + '/octa/round2'
const R3 = N + '/octa/round3'
const C = R3 + '/combined'
const F = R3 + '/nfl'
const JA = R2 + '/judging/anatomy'
const JB = R3 + '/judging/anatomy_b'
const PIN = N + '/wt/engine_pin'
const PY = 'PYTHONPATH=' + PIN + '/src:' + D + '/kit SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 15 /opt/vev/bin/python'
const NOTES = ARGS.notes ? '\nNOTES FROM THE COORDINATOR (newer than everything above; where they differ, the notes hold)\n' + ARGS.notes + '\n' : ''

const CONTEXT = `THE PROJECT
A Python package simulates the development of the blood vessels of the healthy human retina: for one eye (one seed) the arteriole tree and the venule tree in one plane, with calibers down to about 8 um. It is being extended with the capillary beds, the depth of every vessel and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images with exact labels can pre-train machine-learning algorithms. The aim of this stage: healthy eyes, realistic enough for that use.

WHERE THINGS STAND
- The capillary specification is ${D}/capillaries_spec.md (version 2). Its frame stands: the layer model and the avascular zone (section 2), the depth of drawn vessels (3.4), places, pathways, ties, lumens and flow (5), randomness fixed in the tissue and independence of the field (6), targets (7), tests (8). Its pattern of a planar bed (3.1, 3.2) was replaced in three rounds of prototypes.
- The pattern that stands is the refined combined prototype of round 3: ${C}/ (design.md, proto/ with README.txt, networks/ for the eyes 6001 to 6008 at 3 mm and 6001 at 6 mm, measured.json, log.md, sheets/). Two independent judges measured it; the second report is ${JB}/report.md (read section 0, the rules, the rows on the nerve fibre bed and "what is left"; the code with its self-tests is ${JB}/code, README.md first; it is a copy of the round 2 judge's code ${JA}/code with additions). Verdict: every rule kept (the same tissue in 64 comparisons of two fields on twelve eyes, the same bytes, a removal with a bound of 0.5 mm, no lumen from a solve, cost inside the limits); it is the only design in which every vessel lies on a way from an artery to a vein whatever field is cut.
- What that judge left open, and what this stage is for: **the bed of the nerve fibre layer is still round 1's rule with two numbers changed, not the specification's rule 3.6.** Its thinning along the fibre axis chains from one capillary to the next, so its reach has no bound by rule (measured: pieces of the bed differ up to 0.85 mm from the edge of the built box of 1.0 mm); 142 +- 56 of its lumens per 3 mm field pass through another lumen, 112 of them through drawn vessels; its length at 2 mm nasal is at the target (21.1 +- 6.1 mm/mm2 against 21.0, Chan 2012) only since its builder set a factor (rpc_more 0.75) on that judge's number. Its joins and its links to the superficial bed are round 1's as well.
- Other things that judge left open are NOT this stage's: the flow of the grown beds (places and pathways; it waits for the question of the trees near the macula), the loop size of the intermediate bed, the superficial bed's largest part (0.948 / 0.938 where 0.95 is asked). Do not change the grown beds, the ring, the wiring of the beds 1 to 3 or the trees.
- The trees near the macula are in question elsewhere (which thin vessels of the node table are drawn at all); that changes which drawn vessels a capillary of this bed meets, not its rule. Build on the trees as the refined prototype has them.
- The instrument: a renderer on the specification's core chain exists; the fixed copy that both judges of round 3 used is ${R3}/render_v1/ (README.md says how to call it; forms "all" = every capillary and "loss" = after a stand-in loss; devices angiovue_3mm, triton_3mm, plex_3mm; 40 to 50 s per eye and device). Its numbers are being fitted again elsewhere; here it is a fixed instrument for a comparison before and after.
- What real pictures say about this bed, as far as verified: ${N}/octa/research/plexuses_verified.md (the radial peripapillary capillaries: long, straight, parallel to the nerve fibres, few joins, densest about the nerve head and along the arcades, absent at the fovea) and depth_flow_verified.md. The experiment on why real beds look open (${N}/octa/continuity/verify/verify_answer.md, checked) names as firm on the network's side: no long straight vessels of 12 to 20 um in real pictures, and the nerve fibre bed by rule 3.6.
${NOTES}
RULES OF EVIDENCE
- No composite realism score. Each quantity by itself, real or target beside simulated.
- Test parts stay unseen by everything that shapes the simulator: Giarratano's traced regions 1 to 30 may be looked at and measured (31 to 55 never: name the regions in every script, no wildcard); of ROSE-1 only the training folders, numbers only; OCTA-500 not at all. OCTAGON, AROMA and the reference figures are in no test. The ROSE data under ${N}/octa/restricted are restricted (its README.txt): no ROSE image in any sheet outside ${N}/octa/restricted/_sheets/.
- A number of a generator that was set on data is listed with what it was set on.
- A network changed for a test (a bed left out, vessels taken away) is a probe: it is named a probe wherever it is shown or scored, never a model. A change of the network is judged in pictures at equal length of line (the cut that leaves the same length of crest line per area in both pictures), never at a fixed share of white.
- When you pass on what a colleague found and nobody checked, say that it is unverified.

TOOLS AND RULES
- Python: ${PY} script.py  (import interchange as ix: ix.load(prefix) gives nodes, segments, meta). The prototypes run on this pinned copy of the engine (${PIN}/src). Growing an eye: from vivarium_eye_vessels.retina import plexus; state = plexus.run(seed) (about 6 to 15 s on this machine). The prototypes cache grown eyes beside themselves (a module-level CACHE path in grow.py): point it into your own folder.
- Real pictures on disk: ${N}/octa/data/inventory_checked.md says what each set is: OCTAGON (Topcon Triton, healthy eyes, 3 mm and 6 mm), AROMA (Zeiss PLEX Elite, 3 mm, quality grades), Giarratano (AngioVue superficial regions of 91 x 91 px with every visible vessel traced by hand).
- The machine has four cores and 15 GB of memory that many jobs share. A queue of network trainings of another experiment has priority: run every compute at nice 15 (the command above does), one process at a time, one thread, no parallel pools, any process under about 2 GB, every queue resumable (it may be cut by a restart: a stage that starts again reads its own log.md and continues). Do not import torch.
- Disk is short (about 12 GB free for everything): a 3 mm network is about 12 MB; keep the delivered networks and delete what you build for tests when it is measured; say how much your folder holds.
- Write only under ${F}/. Do not edit ${C}/, the judges' folders, the specifications or the repository; copy what you need to change.
- Keep a running log (log.md in your folder) of every hypothesis, what you ran and what came out. Read the clock (date -u) for every time you write down; do not estimate times.
- Evidence that arrives after this task was written is put into ${F}/ as files named NOTE_FROM_THE_COORDINATOR_<time>.md: look for them when you start and again about every hour, and say in your log that you read them.
- Put nothing that identifies a person or this project into any web request.`

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    design_path: { type: 'string' },
    summary: { type: 'string', description: 'the bed as built, item by item of rule 3.6, in plain words' },
    departures_from_the_rule: { type: 'array', items: { type: 'string' }, description: 'where the build differs from the text of 3.6 and why; empty if nowhere' },
    rules: { type: 'array', items: { type: 'object', properties: { rule: { type: 'string' }, result: { type: 'string' }, kept: { type: 'boolean' } }, required: ['rule', 'result', 'kept'] } },
    reach: { type: 'string', description: 'the bound of the reach of the bed by its rule, term by term, and what was measured with smaller halos' },
    rows: {
      type: 'array',
      items: {
        type: 'object',
        properties: { quantity: { type: 'string' }, target_or_real: { type: 'string' }, before: { type: 'string', description: 'the refined combined prototype as delivered' }, now: { type: 'string' }, by_whose_code: { type: 'string' }, verdict: { type: 'string', enum: ['meets', 'near', 'misses', 'no target', 'not measured'] } },
        required: ['quantity', 'target_or_real', 'before', 'now', 'by_whose_code', 'verdict'],
      },
    },
    other_beds_unchanged: { type: 'string', description: 'the comparison that shows the beds 1 to 3, the ring and the drawn vessels are as delivered, and what a link changes in bed 1' },
    nerve_head: { type: 'string', description: 'what was built and measured at the nerve head, or plainly that it was not' },
    networks: { type: 'array', items: { type: 'string' } },
    sheets: { type: 'array', items: { type: 'string' } },
    set_on_data: { type: 'array', items: { type: 'string' } },
    for_the_specification: { type: 'array', items: { type: 'string' }, description: 'what the text of 3.6 and of 2.2 should say after this build: each item of the rule kept, changed (old and new wording) or struck, with the evidence' },
    still_gives_it_away: { type: 'array', items: { type: 'string' } },
    not_done: { type: 'array', items: { type: 'string' } },
    cost: { type: 'string' },
  },
  required: ['design_path', 'summary', 'departures_from_the_rule', 'rules', 'reach', 'rows', 'other_beds_unchanged', 'nerve_head', 'networks', 'sheets', 'set_on_data', 'for_the_specification', 'still_gives_it_away', 'not_done', 'cost'],
}

const JUDGE_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    rules: BUILD_SCHEMA.properties.rules,
    rows: {
      type: 'array',
      items: {
        type: 'object',
        properties: { quantity: { type: 'string' }, target_or_real: { type: 'string' }, before: { type: 'string' }, now: { type: 'string' }, verdict: { type: 'string', enum: ['inside the target', 'near', 'outside', 'no target'] } },
        required: ['quantity', 'target_or_real', 'before', 'now', 'verdict'],
      },
    },
    pictures: {
      type: 'array',
      items: {
        type: 'object',
        properties: { quantity: { type: 'string' }, slab_and_device: { type: 'string' }, real: { type: 'string' }, before: { type: 'string' }, now: { type: 'string' }, verdict: { type: 'string', enum: ['nearer to real', 'unchanged', 'farther from real', 'all miss alike'] } },
        required: ['quantity', 'slab_and_device', 'real', 'before', 'now', 'verdict'],
      },
    },
    is_it_rule_3_6: { type: 'string', description: 'item by item: does the code do what the text of 3.6 says; where not, is the departure stated by the builder and is it sound' },
    faults_repaired: { type: 'array', items: { type: 'string' } },
    faults_left_or_new: { type: 'array', items: { type: 'string' }, description: 'most serious first, each with its number and where in the code or the rule it comes from' },
    claims_not_reproduced: { type: 'array', items: { type: 'string' } },
    for_the_specification: { type: 'array', items: { type: 'string' } },
    fit_to_replace_the_bed: { type: 'string', enum: ['yes', 'yes, with the faults named', 'no'] },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'rules', 'rows', 'pictures', 'is_it_rule_3_6', 'faults_repaired', 'faults_left_or_new', 'claims_not_reproduced', 'for_the_specification', 'fit_to_replace_the_bed', 'verdict'],
}

phase('Build')
const built = await agent(
  `${CONTEXT}

YOUR TASK: rebuild the bed of the nerve fibre layer (bed 0) of the refined combined prototype by rule 3.6 of the specification, and show what that does. Work in ${F}/build/: copy ${C}/proto to ${F}/build/proto and change the copy. Read first: ${D}/capillaries_spec.md sections 2.2 (where each bed is, how much of it, how deep: the sheets of this bed, rpc_from, rpc_rise, rpc_sheets, rpc_levels, rpc_limits), 3.6 in full (items 1 to 7), 3.4 (depth of drawn vessels), 3.2 steps 6 and 8 (blind ends, parts without a way), 5.1 item 4 and 5.2 item 9 (places and ties on the nerve head), 6.1 and 6.2 (randomness fixed in the tissue, independence of the field), the appendix rows of the rpc_ parameters; then ${C}/design.md (what the prototype does now, its section on this bed and "what is left"), the code of the bed in ${C}/proto (field.py, beds.py, wire.py, assemble.py: find where round 1's rule lives and what calls it), and the rows on this bed in ${JB}/report.md.

WHAT TO BUILD
1. Rule 3.6, items 1 to 7, as the text says: starting places on a lattice with a hashed jitter and a keeping probability; a hashed length and a gap across the fibres; the clash rule in the frame of the fibre axis with a FIXED number of passes (this is what gives the bed a bound: say the bound term by term); tracing along the fibre axis in steps of 20 um written as two pieces of 10 um; ends where the sheet is not present and 4 um before the wall of a drawn vessel whose lumen holds the depth of the sheet there; depth by 2.2 with its two limits, the levels moving over 10 um of thickness where a sheet is added; joins every 0.14 mm to the nearest point of another capillary of the same sheet within 0.07 mm, both neighbours reaching out, two joins between the same two capillaries less than 40 um apart made one; links to the superficial bed (bed 1) at each end and every 0.30 mm within 0.12 mm in the plane, kept a fifth of the edge's length from its junctions, the edge split there; parts with neither link nor place removed; blind ends beyond the last join, link or place removed. Every choice a hash of whole numbers that name something the tissue has (the prototype's hashing.py); no generator with state; nothing that depends on the order in which things are handled.
2. Where the text cannot be built as written, or where building it shows the text is wrong (the specification itself calls items 4, 6 and 7 untested), do what is sound, and list every departure with its reason and the wording the specification should have.
3. No lumen of this bed through another lumen. Through a drawn vessel: none (item 4 is the rule; check it against arteries, veins and the thin drawn twigs alike). Through a capillary of the beds 1 to 3 or a vessel between beds: count them per 3 mm field (the judge's crossings.py and its row "lumens through each other"); where the layer model gives this bed and the superficial bed different depths they pass over each other, where the layers are one slab they must not interpenetrate: say what rule you use there (a level a diameter apart, a join, an end), and what number is left.
4. The other beds, the ring, the vessels between beds and the drawn vessels stay as delivered, piece for piece, except that an edge of bed 1 is split where a link lands. Show it by a comparison of your networks against ${C}/networks for the eight eyes.
5. The nerve head. The delivered fields are macular. Build one field of 4.5 mm about the centre of the disc for eye 6001 and for two more eyes (if the prototype cannot build a field there, say exactly what stops it and how much work it would be; do not rebuild the prototype for it). The specification gives the bed places of its own and ties to the drawn vessels on the nerve head (5.1 item 4, 5.2 item 9) and says that nobody knows how much of the bed its last rule removes there (risk 5): measure it. Hold the bed about the disc against what plexuses_verified.md gives for the radial peripapillary capillaries (density by sector and by distance from the disc margin, where published).

THE RULES OF ROUND 3 HOLD FOR THE WHOLE PROTOTYPE WITH THE NEW BED (a build that breaks one is not delivered; if one cannot be kept, say so plainly and stop there rather than hide it)
 A1. The same tissue in every field: no piece, lumen or label differs between two fields of one eye where they overlap, the field proper and the saved margin alike, for a field with the same centre (3 mm in 6 mm), another centre (4 mm about (0.5, 0)) and an odd one (3 mm about (0.137, -0.291)), in the eyes 6001 to 6008 and two eyes that nobody tuned on (6101, 6102). The judge's test: ${JB}/code/same_tissue.py with queue_same_shifted.sh and queue_odd_field.sh beside it (copy them).
 A2. The same bytes from two fresh processes with different PYTHONHASHSEED.
 A3. A bounded reach of this bed, STATED term by term from its rule (clash distance times passes, half a length, a join, a link, the removal of parts and of blind ends), measured by building with smaller halos (0.6, 0.8, 0.9 mm against the default), and smaller than what the prototype builds beyond what it saves, with room to spare. If the removal of parts without a link reads further than a stated distance, bound it as the prototype bounds its own removal (design.md of the combined prototype, the rule with prune_reach).
 A4. Every vessel of the bed lies on a way from a drawn artery to a drawn vein in the graph (it hangs on bed 1, so by the ways of bed 1); no blind end, no island.
 A5. Cost: a 3 mm field in at most 20 s and 1 GB, a 6 mm field in at most 60 s and 2 GB on this shared machine (the refined prototype's own numbers are in its design.md: say what the new bed adds).

WHAT TO MEASURE (beside the refined prototype as delivered, eight eyes, with the judge's code where it has the row and with your own where it has none; say whose)
- Length per area of the bed in the 1 x 1 mm window at (2, 0) (target 21.0 mm/mm2 +- 12 %, Chan 2012, for the mean of eight eyes) WITHOUT a factor set on a judge's number: if the rule as written misses the target, say by how much and which number of the rule sets it (the keeping probability of item 1 is derived from the target; blind ends removed by item 7 are not counted).
- The profile of the bed from the fovea out and by side (nasal, temporal, superior, inferior) in rings of 0.25 mm within the 3 mm field and to 3 mm in the 6 mm field of eye 6001: how much line does this bed add to a superficial slab of a 3 mm scan, and where.
- Length of a capillary between its ends, straightness (length over chord), angle to the fibre axis; joins per mm; the share of the area of the bed in closed loops and their area (the specification derives rpc_join_every from Chan's loop area of 4,940 um2; the round 1 judge found growth's bed closed to 0.15 to 0.21 only); links per mm and how many capillaries have none.
- Depth: share of the length outside the nerve fibre layer by the layer file (mesh 0.4 %, growth 9.6 %); the largest step of depth within one piece of 20 um (version 1: 15 to 29 um).
- Lumens through lumens (item 3 above), before and after.
- Flow by the specification's solve (the judge's flow_solve.py; build with flow=True as the prototype does) for eye 6001 and one more: mean red-cell speed in this bed, SD over mean, the share of its length below a tenth of the mean speed of the bed. A capillary that hangs on bed 1 at two points of nearly equal pressure stands still: say how much of the bed does, and whether a rule of the links would mend it (for instance links that prefer an arterial side at one end and a venous side at the other); do not build that rule unless it is small and keeps every rule above, but say what it would take.
- The look. Render eye 6001 and three more (forms "all" and "loss", triton_3mm and plex_3mm; superficial slab; ${R3}/render_v1) before and after, beside real OCTAGON and AROMA pictures, and LOOK at the sheets yourself (you are an AI vision model: say so where you report what you saw; it is weak evidence): does the nasal side of a 3 mm scan show the long parallel capillaries that real scans show there, and is anything in the new bed a tell (fences, combs, rows too regular, ends in a line along a vessel)? Then the judge's picture measures of the superficial slab at equal length of line (closed share of the dark ground, share of line in short pieces between two forks, alignment between neighbouring strands, free ends per mm; ${JB}/pictures and its code say how): before and after, real beside.

DELIVER under ${F}/build/: design.md (the bed item by item; every departure from the text; the reach; every number set on data and on what; what still gives it away), proto/ (the whole prototype, callable as the refined one is), networks/ (eyes 6001 to 6008 at 3 mm, 6001 at 6 mm, the disc fields if built), measured.json, sheets/, log.md. A cut stage continues from its log.

Return the structured summary. In for_the_specification write the wording that sections 3.6 and 2.2 should have after this build.`,
  { label: 'build:nerve-fibre-bed', phase: 'Build', schema: BUILD_SCHEMA },
)

phase('Judge')
const judged = await agent(
  `${CONTEXT}

YOUR TASK: judge, independently, the bed of the nerve fibre layer that a colleague rebuilt by rule 3.6 on the refined combined prototype. The colleague's folder is ${F}/build/ (design.md, proto/, networks/, measured.json, sheets/, log.md). The builder's summary, for orientation only and not to be trusted: ${JSON.stringify(built)}

Do not trust the builder's numbers and do not use the builder's measuring scripts. Write under ${F}/judge/. Copy the second judge's code (${JB}/code; README.md first) and apply it unchanged in its definitions, so that every number stands beside that judge's numbers for the refined prototype (${JB}/report.md, report.json); where you find a fault in that code, fix it in your copy, say so, and say which earlier numbers it would change. Build every network you measure yourself, each in a fresh process, with a byte copy of the builder's proto/ (and say whether your builds are the delivered networks byte for byte).

1. Is it rule 3.6? Read the text of 3.6 and 2.2 and the builder's code, item by item: lattice and keeping probability, lengths and gaps, the clash rule and its number of passes, tracing and ends, depth and limits, joins, links, removal of parts and of blind ends, the nerve head. For every departure: is it stated, is the reason sound, is the proposed wording right. Look in the code for a generator with state, for an order of handling that can change a result, and for any number that leans on a test part or on a judge's number.
2. The rules, for the whole prototype with the new bed: the same tissue in two fields (field proper and saved margin; concentric, shifted, odd) on the eyes 6001 to 6008, on 6101 and 6102 and on two eyes that nobody has built; the same bytes from two fresh processes with different PYTHONHASHSEED; the reach: the builder's stated bound checked against the rule term by term, and measured with smaller halos on at least three eyes (does any piece or lumen of the field proper or of what is saved differ beyond the bound?); every vessel of the bed on a way from an artery to a vein, no blind end, no island; cost and peak memory at 3 and 6 mm beside the refined prototype's.
3. The other beds: are the beds 1 to 3, the ring, the vessels between beds and the drawn vessels the delivered ones of ${C}/networks piece for piece, apart from edges of bed 1 split at links? Does a split change a lumen, a label or a way of bed 1?
4. The rows of the bed, eight eyes, beside the refined prototype (that judge's numbers) and the targets: length per area at 2 mm nasal (21.0 +- 12 %; is any factor set on a judge's number left?), the profile from the fovea and by side, length and straightness of a capillary, angle to the fibre axis, joins and links per mm, closed loops and their area, depth inside the layer and the largest step, lumens through lumens (through drawn vessels; through capillaries of other beds and vessels between beds; at one depth), crossings en face with the superficial bed.
5. Flow of eye 6001 and one more by the specification's solve: speed in this bed, its evenness, the share of its length nearly at rest; and whether the new bed changes the rows F3 to F8 of the other beds or the pressure the solve needs at the roots.
6. The nerve head, if the builder built fields there: build one yourself; how much of the bed the removal takes; the places and ties; the density about the disc against plexuses_verified.md.
7. Pictures. Render the eyes 6001 to 6004 before (the delivered refined prototype) and after, superficial slab, triton_3mm and plex_3mm, form "all" and "loss" (${R3}/render_v1); the picture measures of the second judge at equal length of line beside the real OCTAGON and AROMA numbers of that judge's report: closed share, links, alignment, free ends, and the count of straight lines aimed at the fovea on circles (the bed should not add any). Look at the sheets yourself (you are an AI vision model: say so; weak evidence): is the bed a tell?
8. Try to break it: an eye with a very small and one with a very large avascular zone (among 6101 to 6104), a field at the temporal edge of what the prototype can build, a field whose border cuts a long capillary of the bed, a drawn vessel that runs along the fibre axis for a long way (do capillaries pile up beside it, or leave a lane?).

Deliver ${F}/judge/report.md and report.json: is it rule 3.6; the rules; the rows before and after with targets; pictures; faults repaired; faults left or new, most serious first, each with where it comes from; the builder's claims you could not reproduce; what the specification should say; a verdict in plain words on whether this bed can replace round 1's in the pattern. No composite score.`,
  { label: 'judge:nerve-fibre-bed', phase: 'Judge', schema: JUDGE_SCHEMA },
)

return { built, judged }
