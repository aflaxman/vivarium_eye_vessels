export const meta = {
  name: 'round3-nfl-mend',
  description: 'E32: the bed of the nerve fibre layer, rebuilt by rule 3.6 and judged fit for macular fields only, mended by its judge\'s list (nothing left on no way, the wall in space, the nerve head, the ladder look, the still tenth) and judged again',
  phases: [
    { title: 'Mend', detail: 'the judge\'s list worked into the rebuilt bed, on development eyes; the amended text of the rule written from the code' },
    { title: 'Judge', detail: 'independent: every fault of the first judgement closed or not, the rules of the pattern, fresh eyes, pictures' },
  ],
}

const N = args.scratch
const D = N + '/octa/design'
const R2 = N + '/octa/round2'
const R3 = N + '/octa/round3'
const C = R3 + '/combined'
const F1 = R3 + '/nfl'
const F = R3 + '/nfl2'
const JA = R2 + '/judging/anatomy'
const JB = R3 + '/judging/anatomy_b'
const PIN = N + '/wt/engine_pin'
const PY = 'PYTHONPATH=' + PIN + '/src:' + D + '/kit SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 15 /opt/vev/bin/python'
const NOTES = args.notes ? '\nNOTES FROM THE COORDINATOR (newer than everything above; where they differ, the notes hold)\n' + args.notes + '\n' : ''

const CONTEXT = `THE PROJECT
A Python package simulates the development of the blood vessels of the healthy human retina: for one eye (one seed) the arteriole tree and the venule tree in one plane, with calibers down to about 8 um. It is being extended with the capillary beds, the depth of every vessel and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images with exact labels can pre-train machine-learning algorithms. The aim of this stage: healthy eyes, realistic enough for that use.

WHERE THINGS STAND
- The capillary specification, version 3: ${D}/v3/capillaries_spec_v3.md (5,166 lines). The pattern of the beds is the refined combined prototype of round 3, ${C}/ (design.md, proto/ with README.txt, networks/, measured.json), which is being ported into the package now, piece for piece. In that port the bed of the nerve fibre layer (bed 0) is still round 1's rule, carried behind an interface (section 3.6 of version 3: NerveFibreRequest and NerveFibreBed; read it): the generator of this experiment is what plugs in there later.
- The bed was rebuilt by rule 3.6 of the specification in the last stage: ${F1}/build/ (design.md with its fourteen departures from the rule's text, proto/ with the module nfl.py, networks/, measured.json, log.md, sheets/; code and probes under work/).
- An independent judge measured it: ${F1}/judge/report.md and report.json (code/, log.md beside them). ITS VERDICT IS THE STARTING POINT OF THIS STAGE: the bed can replace round 1's in macular fields, and not yet on a field that holds the nerve head. Mended against round 1's bed: it lies in its layer, runs through no other lumen in the macula, holds the amount rule 2.2 asks eye by eye (20.6 mm/mm2 at 2 mm nasal against a published 21.0), follows the fibres, has the published spacing beyond the disc margin, and the other beds no longer depend on it; the same tissue in 68 of 68 comparisons and the same bytes in 17 of 17 pairs. NOT RIGHT (the judge's 'faults left or new', eight of them, with the place in the code for each; read them in report.md):
  1. 'Every vessel on a way from an artery to a vein' is broken wherever a dead part is wider than 0.5 mm: disc field of eye 6003 (34 vessels, 3.17 mm), disc field of eye 6002 (an island of 0.28 mm), the 6 mm field of eye 6005 (44 pieces). From the removal (bound tested before the peel, islands not looked at, the peel without a bound) together with the order 'beds 1 to 3 closed before bed 0'.
  2. The nerve head: the removal takes 40.7 to 53.5 % of the bed on the head; 28 to 30 tips of drawn vessels have nothing at them; 30 to 47 pieces of the bed lie inside drawn lumens in space at the disc margin in each of four eyes (the wall is asked at the point nearest in the plane; the builder's probe that asks it in space leaves none and gives the macular field byte for byte).
  3. Where it is dense the bed is a ladder: 84.5 % of its length within 10 degrees of the fibre axis and 11.1 % within 10 degrees of the perpendicular; capillaries ruler-straight (length over chord 1.000; 1.07 between junctions where target A7 asks 1.10); a link every 88 um; 47 ends per mm2, a quarter of them in rows 3 to 8 um from a drawn wall; links piled beside drawn vessels; closedness 0.145 where A4 asks 0.60; loop area wall to wall 3,450 um2 where A3 asks 4,940 +- 25 %.
  4. No picture row at equal length of line comes nearer to real scans, and the tracer's free ends per mm on the AngioVue go a little farther from them.
  5. A tenth of the bed stands nearly still (share of its length below a tenth of its mean speed 0.094 where F5 asks at most 0.06 of the other beds): a part is on a way as soon as two links hang it on bed 1, wherever they land.
  6. The stated bound of the reach (1.01 mm) is not the sum of its own table (the peel has no bound in the code).
  7. The amount hangs on the drawn table (walls take 18 % of what is traced) and on the threshold of the layer (17.9 um against a layer of about 20 um).
  8. Two wordings that the builder proposed for the specification are not the rules built.
- What real pictures say about this bed, as far as verified: ${N}/octa/research/plexuses_verified.md (the radial peripapillary capillaries: long, straight, parallel to the nerve fibres, few joins, densest about the nerve head and along the arcades, absent at the fovea) and depth_flow_verified.md.
- The trees near the macula are in question elsewhere (which thin vessels of the node table are drawn at all, and an experiment on the growth engine): that changes which drawn vessels a capillary of this bed meets, not its rule. Build on the trees as the refined prototype has them, and write the interface so that a new drawn table changes the amount and the head, not the rule.
- The instrument: the fixed renderer that the judges of round 3 used is ${R3}/render_v1/ (README.md says how to call it; forms "all" and "loss"; devices angiovue_3mm, triton_3mm, plex_3mm; 40 to 50 s per eye and device). Here it is a fixed instrument for a comparison before and after, nothing more.
${NOTES}
RULES OF THE PATTERN (they held for the rebuilt bed but for the fourth, and must hold after the mend)
A1 the same tissue in every field (field proper and saved margin; concentric, shifted, odd fields). A2 the same bytes from two fresh processes with different PYTHONHASHSEED. A3 a bounded reach, stated as a sum that holds and measured with smaller halos. A4 every vessel on a way from an artery to a vein, no blind end, no island: IN EVERY FIELD, the nerve head included. A5 cost and peak memory beside the refined prototype's (a 3 mm field in under 20 s and 1 GB). No generator with a state: every draw is a hash of the eye's key, a stream and whole numbers that name something of the tissue. No lumen from a solve: geometry may not read a pressure or a flow. The other beds piece for piece what they are without bed 0.

RULES OF EVIDENCE
- No composite realism score. Each quantity by itself, real or target beside simulated.
- Development eyes, on which rules may be shaped and numbers set: 6001 to 6008. Everything else is for judging: say for every number of a rule on which eyes it was set.
- Test parts stay unseen by everything that shapes the simulator: Giarratano's traced regions 1 to 30 may be measured (31 to 55 never: name the regions in every script, no wildcard); of ROSE-1 only the training folders, numbers only; OCTA-500 not at all. The ROSE data under ${N}/octa/restricted are restricted (its README.txt): no ROSE image in any sheet outside ${N}/octa/restricted/_sheets/. No real scan in a sheet that is named for the owner.
- A network changed for a test is a probe: named a probe wherever it is shown or scored, never a model. A change of the network is judged in pictures at equal length of line, never at a fixed share of white.
- A judgement of a picture is that of an AI vision model: say so. When you pass on what a colleague found and nobody checked, say that it is unverified. The person who owns the project is 'the owner' and 'they'; an author of a paper is named, never called he or she.

TOOLS AND RULES
- Python: ${PY} script.py  (import interchange as ix: ix.load(prefix) gives nodes, segments, meta). The prototypes run on this pinned copy of the engine (${PIN}/src). The prototypes cache grown eyes beside themselves (a module-level CACHE path in grow.py): point it into your own folder, or reuse ${F1}/build/cache and ${F1}/judge's grown eyes read-only by copying.
- The measuring code of the second judge of round 3: ${JB}/code (README.md first; same_tissue.py, the rows A1 to K1, the flow solve); the first judge of this bed added scripts under ${F1}/judge/code.
- The machine has four cores and 15 GB of memory that many jobs share, and it was restarted once tonight. A queue of network trainings of another experiment has priority: run every compute at nice 15 (the command above does), one process at a time, one thread, no parallel pools, any process under about 2 GB (a process of the last stage took 13 GB and was killed three times: build in pieces), every queue resumable. Do not import torch. A stage that starts again reads its own log.md and continues.
- Disk is short (about 11 GB free for everything): a 3 mm network is about 12 MB; keep the delivered networks and delete what you build for tests when it is measured; keep your folder under 500 MB at any time and say how much it holds at the end.
- Write only under ${F}/ (your own sub-folder). Do not edit ${C}/, ${F1}/, the judges' folders, the specifications or the repository; copy what you need to change.
- Keep a running log (log.md in your folder) of every hypothesis, what you ran and what came out. Read the clock (date -u) for every time you write down; do not estimate times.
- Evidence that arrives after this task was written is put into ${F}/ as files named NOTE_FROM_THE_COORDINATOR_<time>.md: look for them when you start and again about every half hour, and say in your log that you read them.
- Put nothing that identifies a person or this project into any web request.`

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    design_path: { type: 'string' },
    summary: { type: 'string' },
    faults: { type: 'array', items: { type: 'object', properties: { fault: { type: 'string' }, what_was_done: { type: 'string' }, before: { type: 'string' }, now: { type: 'string' }, closed: { type: 'string', enum: ['closed', 'better', 'not closed', 'declared as a miss'] } }, required: ['fault', 'what_was_done', 'before', 'now', 'closed'] } },
    rules: { type: 'array', items: { type: 'object', properties: { rule: { type: 'string' }, result: { type: 'string' }, kept: { type: 'boolean' } }, required: ['rule', 'result', 'kept'] } },
    numbers_set: { type: 'array', items: { type: 'string' }, description: 'every number of a rule that was set or changed in this stage, its value, and on which eyes and by which measure it was set' },
    amended_text_path: { type: 'string', description: 'the text for the specification (3.6, 2.2, 6.2, the interface, the targets of bed 0), written from the code' },
    interface: { type: 'string', description: 'how the generator is called through NerveFibreRequest and NerveFibreBed of specification v3, and what it reads of the drawn vessels and of bed 1' },
    networks: { type: 'array', items: { type: 'string' } },
    sheets: { type: 'array', items: { type: 'string' } },
    not_done: { type: 'array', items: { type: 'string' } },
    folder_mb: { type: 'number' },
  },
  required: ['design_path', 'summary', 'faults', 'rules', 'numbers_set', 'amended_text_path', 'interface', 'networks', 'sheets', 'not_done', 'folder_mb'],
}

phase('Mend')
const built = await agent(
  `${CONTEXT}

YOUR TASK: mend the rebuilt bed of the nerve fibre layer by its judge's list, so that it can replace round 1's bed in EVERY field, and write its rule down from the code. Work in ${F}/build/: copy ${F1}/build/proto to ${F}/build/proto and change only the module of bed 0 (nfl.py) and what calls it; the other beds stay piece for piece what they are without bed 0.

Read first: ${F1}/judge/report.md whole (its sections on the eight faults, 'for the specification' and 'claims not reproduced'), ${F1}/build/design.md (the fourteen departures; departures 1, 2, 3, 5, 6, 8, 12 and 13 are where the faults come from), and section 3.6 with 2.1, 2.2, 5.1, 5.2 and 6.2 of specification version 3.

In this order, each on the development eyes first (6001 to 6008: 3 mm fields at the fovea, the 6 mm fields of 6001 and 6005, the 4.5 mm fields about the disc of 6001 to 6004), with the number before and after and the probe that shows why:
1. NOTHING ON NO WAY (fault 1; rule A4). A removal that leaves no vessel of any bed on no way, no blind end and no island, in every field: the bound tested after the peel, an island removed, a stated bound for the peel, and a rule for a dead part wider than the bound that reads no farther than the bound (a second link or a tie where one can be made, else the part is not made), including a patch of bed 1 that stands dead once bed 0 no longer feeds it. Hold it on all the fields above and on the twelve 6 mm fields that the judge built (its report names them).
2. THE WALL IN SPACE (fault 2, 8): the rule of your predecessor's probe (the axis of a piece nearer in space to the axis of a drawn piece than its lumen radius plus the clearance), as the one rule for capillaries, joins, links and ties; show that the macular fields are what they were (the predecessor says byte for byte) and that no piece of the bed lies inside a drawn lumen in space at the disc margin.
3. THE NERVE HEAD (fault 2): every part of the bed on the head gets a feeding and a draining tie, by a rule (more places; or a bare tip of a drawn vessel takes the nearest free point of the bed, which the predecessor probed and nobody checked). Aim: the removal takes less than a tenth of the bed on the head, no more bare drawn tips than the delivered refined prototype had (18 and 25 in two eyes), and say how much of rule 2.2's amount stands there (it asks 30 to 35 mm/mm2; C6 asks more than 5).
4. THE LADDER (faults 3, 4). Real radial peripapillary capillaries are long, straight and parallel, with few joins: the fault is not that they are parallel but that the bed reads as a regular ladder with rows of ends and piles of links at walls. Try, each as a rule with hashes and each measured by A3 (loop area wall to wall and between centrelines: say which the target means), A4 (closedness), A7 (length over chord), ends per mm2 and their share near walls, links per mm, the picture rows at equal length of line (closed share of the dark ground, free ends per mm, alignment between strands; ${R3}/render_v1, four eyes, two acquisitions), and by looking at enlarged renderings beside the real ones the judge used: (a) a small wander of a capillary's course about the fibre axis (a smooth noise of the tissue, amplitude and wavelength as parameters, inside the layer, never across a neighbour); (b) no link at an end that a drawn wall made, or a link there only where the part would otherwise be on no way; (c) joins that do not stand square (the landing moved along the fibre by a hashed length) and a hashed spacing of the joins. Keep what brings a row nearer to its target or to the real scans without breaking a rule or another row; where a target cannot be met by any of it (A4 0.60 was met by no design), say so and propose the target as a declared miss.
5. THE STILL TENTH (fault 5), as far as the rules allow: a part of the bed carries blood along itself when its links land on vessels of bed 1 on different sides (nearer an arteriole's terminal, nearer a venule's). Geometry may not read a pressure or a flow; it may read what the plan of the eye and bed 1 hold without a solve (the kind and the unit of a pathway, the distance along bed 1 to a terminal). Try a rule of sides for where the links of one part land, measure the share of the bed's length that stands nearly still with the specification's solve (the second judge's code), and say what it needs in the interface.
6. THE REACH (fault 6): state it as a sum that holds, term by term with the bound of the peel, and measure it with halos of 0.2 to 1.5 mm as the judge did.
7. THE AMOUNT (fault 7): no change of rule 2.2. Give the table that the judge asked for (ring 0.5 to 1.4 mm, by side, at 2 mm nasal, on the head; with the prototype's layer model and with the package's), what share the drawn walls take, and how the amount moves when the thinnest drawn vessels (below 12 um, below 15 um) are not drawn (a probe).
8. THE TEXT. Write ${F}/build/spec_3_6_amended.md from the code as it then stands: 3.6 item by item in the specification's manner (a builder who has only this text and the pattern must arrive at your networks: every hash with its stream and names, every number with its value, every order of handling), the amount for 2.2, the reach for 6.2, the interface (NerveFibreRequest, NerveFibreBed: what the generator reads of the drawn vessels, of bed 1 and of the layers, and what it returns), the targets of bed 0 that hold, the ones declared as misses, and the tests (among them: nothing on no way in a disc field; the same tissue in two fields; a field that cuts the nerve head). Say for each of your predecessor's fourteen departures whether it is now the rule, changed or gone.
9. Deliver: the networks of the eyes 6001 to 6008 at 3 mm, of 6001 and 6005 at 6 mm and of 6001 to 6004 about the disc under ${F}/build/networks/ (each with its build record and md5), measured.json with every row before (round 1's bed), after the first rebuild and now, and sheets for looking (${F}/build/sheets/: per eye the superficial slab before, after the first rebuild and now, enlarged where the bed is dense; simulated panels only in the sheets named for_the_owner_*; a sheet with real scans beside them is named with_real_*).
Write ${F}/build/design.md: what you did for each fault, with the numbers; every number set and on which eyes; what is not closed. Return the summary the schema asks for.`,
  { label: 'mend:nerve-fibre-bed', phase: 'Mend', schema: BUILD_SCHEMA },
)

const JUDGE_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    faults: { type: 'array', items: { type: 'object', properties: { fault: { type: 'string' }, builder_says: { type: 'string' }, measured: { type: 'string' }, closed: { type: 'string', enum: ['closed', 'better', 'not closed', 'worse', 'declared as a miss, rightly', 'declared as a miss, wrongly'] } }, required: ['fault', 'builder_says', 'measured', 'closed'] } },
    rules: { type: 'array', items: { type: 'object', properties: { rule: { type: 'string' }, result: { type: 'string' }, kept: { type: 'boolean' } }, required: ['rule', 'result', 'kept'] } },
    rows: { type: 'array', items: { type: 'object', properties: { quantity: { type: 'string' }, target_or_real: { type: 'string' }, round1: { type: 'string' }, first_rebuild: { type: 'string' }, now: { type: 'string' }, verdict: { type: 'string' } }, required: ['quantity', 'target_or_real', 'round1', 'first_rebuild', 'now', 'verdict'] } },
    is_the_text_the_code: { type: 'string' },
    new_faults: { type: 'array', items: { type: 'string' } },
    claims_not_reproduced: { type: 'array', items: { type: 'string' } },
    fit_to_replace_the_bed: { type: 'string', enum: ['yes, in every field', 'yes, in macular fields only', 'no'] },
    verdict: { type: 'string' },
  },
  required: ['report_path', 'faults', 'rules', 'rows', 'is_the_text_the_code', 'new_faults', 'claims_not_reproduced', 'fit_to_replace_the_bed', 'verdict'],
}

phase('Judge')
const judged = await agent(
  `${CONTEXT}

YOUR TASK: judge, independently, the mended bed of the nerve fibre layer. A colleague worked the first judge's list into it: ${F}/build/ (design.md, spec_3_6_amended.md, proto/, networks/, measured.json, log.md, sheets/). Their own summary (nobody checked it): ${JSON.stringify(built)}
You did not build it; assume that it has faults and that its summary says more than its numbers bear. Work in ${F}/judge/ (copy what you run; change nothing of the colleague's). The first judge's report, code and numbers are ${F1}/judge/ (its code may be used after you have read it; its numbers are the 'first rebuild' column).

1. The eight faults, one by one: build the fields yourself (your builds must be the delivered networks byte for byte: check by md5), measure what the first judge measured for that fault, and say closed, better, not closed or worse, or whether a declared miss is declared rightly. For fault 1 search for vessels on no way, blind ends and islands in every field you build, with a count of your own beside the second judge's rows: the development fields, the twelve 6 mm fields of the first judge, disc fields of the eyes 6001 to 6004 and of FOUR eyes nobody has built there (6801 to 6804), and fields that cut the nerve head.
2. The rules A1 to A5 for the whole prototype with the mended bed, on the eyes 6001 to 6008, 6101 to 6104, 6701, 6702 and 6801 to 6804: the same tissue in two fields (concentric, shifted, odd, cutting the head, the dense nasal field), the same bytes from fresh processes with different PYTHONHASHSEED, the reach with halos of 0.2 to 1.5 mm, cost and memory at one load. No generator with a state, no order of handling that can change a result, no pressure or flow read by geometry (read the code for it), no number set on a judging eye or on a test part (the builder's list of numbers set against the log's times).
3. The other beds: piece for piece what they are without bed 0 (a probe), in six eyes.
4. The rows of the bed on eight eyes beside round 1's bed and the first rebuild: the amount by ring and side and at 2 mm nasal (21.0 +- 12 %), on the head; lumens; course (length over chord, angle to the fibre axis); joins and links per mm; ends per mm2 and near walls; closedness and loop area (wall to wall and between centrelines); the flow of two eyes by the specification's solve (speed in the bed, the share nearly at rest, and whether any flow row of another bed got worse).
5. Pictures: render the eyes 6001 to 6004 with round 1's bed, the first rebuild and the mended bed (superficial slab, triton_3mm and plex_3mm, form "all", two acquisitions), the picture measures at equal length of line with the noise of two acquisitions beside every difference, and LOOK at enlarged crops where the bed is dense, beside real scans (OCTAGON, AROMA graded Good): does it still read as a ladder? Your look is an AI vision model's: say so, and say what you would want a person to look at.
6. The text ${F}/build/spec_3_6_amended.md against the code, item by item: would a builder with the text alone arrive at these networks? Every place where the text and the code differ, with which one the networks follow; the interface against section 3.6 of specification version 3 (can the generator be called through NerveFibreRequest as that text has it? what would have to change there?).
7. Try to break it: an eye with a very small and one with a very large avascular zone (among 6101 to 6104), a field at the temporal edge of what the prototype can build, a field of 12 mm if the machine allows it in pieces under 2 GB (say what it costs), the thinnest drawn vessels taken away (a probe: does the rule still hold, how does the amount move).
Write ${F}/judge/report.md and report.json and return the summary the schema asks for. No composite score: each number stands by itself.`,
  { label: 'judge:mended-nerve-fibre-bed', phase: 'Judge', schema: JUDGE_SCHEMA },
)

return { built, judged }
