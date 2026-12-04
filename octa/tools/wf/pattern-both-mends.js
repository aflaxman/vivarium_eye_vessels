export const meta = {
  name: 'pattern-both-mends',
  description: 'E37: the removal of dead capillary patches and the mended bed of the nerve fibre layer were each built alone; build them together in one copy of the prototype, in both orders of the two steps, measure what each order leaves, takes and shows, and have it judged on fresh eyes',
  phases: [
    { title: 'Combine', detail: 'one copy of the prototype with both mends and a switch for the order; held against the two stages; measured on the shaping eyes; the text of the steps written from the code' },
    { title: 'Judge', detail: 'independent: both orders on fresh eyes, the rules of the pattern, the holes in the terms of published healthy eyes, the text against the code' },
  ],
}

const N = args.scratch
const D = N + '/octa/design'
const R3 = N + '/octa/round3'
const C = R3 + '/combined'
const F1 = R3 + '/nfl'
const F2 = R3 + '/nfl2'
const F3 = R3 + '/dead'
const F = R3 + '/both'
const JB = R3 + '/judging/anatomy_b'
const PIN = N + '/wt/engine_pin'
const PY = 'PYTHONPATH=' + PIN + '/src:' + D + '/kit SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 15 /opt/vev/bin/python'
const NOTES = args.notes ? '\nNOTES FROM THE COORDINATOR (newer than everything above; where they differ, the notes hold)\n' + args.notes + '\n' : ''

const CONTEXT = `THE PROJECT
A Python package simulates the development of the blood vessels of the healthy human retina: for one eye (one seed) the arteriole tree and the venule tree in one plane, with calibers down to about 8 um. It is being extended with the capillary beds, the depth of every vessel and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images with exact labels can pre-train machine-learning algorithms. The aim of this stage: healthy eyes, realistic enough for that use.

WHERE THINGS STAND
- The capillary specification, version 3: ${D}/v3/capillaries_spec_v3.md. The pattern of the beds is the refined combined prototype of round 3, ${C}/ (design.md, proto/ with README.txt, networks/, measured.json). It is being carried into the package now, byte for byte, up to a checkpoint. NOTHING OF YOURS GOES INTO THE PACKAGE OR THE REPOSITORY: what comes of this stage is a tested copy of the prototype and the text of its steps, which later work packages carry over after that checkpoint.
- TWO MENDS OF THAT PATTERN WERE BUILT, EACH ALONE, in copies of the prototype:
  1. THE MENDED BED OF THE NERVE FIBRE LAYER (bed 0): ${F2}/build/ (design.md, spec_3_6_amended.md, proto/ with nfl.py and the call in field.py) and its independent judge ${F2}/judge/ (report.md, report.json, log.md, code/). The judge found it fit to replace round 1's bed in macular fields and not at the nerve head (its rule of ties there). It is laid when the three grown beds stand and AFTER the removal of what lies on no way; its switch 'revive' lets it land on what that removal left standing. It was built on the removal as delivered (bound 0.5 mm).
  2. THE REMOVAL OF WHAT LIES ON NO WAY, with its bound raised from 0.5 to 1.0 mm: ${F3}/build/ (design.md, spec_step11_amended.md, findings.md, log.md, proto/ = the frozen copy, proto0/ = the prototype unchanged, code/ with gaps.py for the holes, the census and the rows) and its independent judge ${F3}/judge/ (STILL AT WORK when this stage begins: read its log.md and, when it exists, its findings.md; what it finds wrong in the mend is yours to take into account and to name). The frozen copy lays NO bed 0 at all (its switch bed0: 'none', or 'before' for round 1's bed, which then stays in the graph of the removal).
- WHAT THE BUILDER OF THE REMOVAL FOUND, unverified until its judge has reported: most of what is lost does not come from the bound but from THE ORDER OF THE TWO STEPS. With no bed 0 in the graph when the removal runs, parts of the superficial bed that lay on a way only through bed 0 go: 3.0 / 6.3 / 10.0 mm per field of 3 / 4 / 6 mm, in every field; the largest hole of a 6 mm field (the largest circle that holds no vessel of the superficial bed, no drawn lumen and no place barred to the bed) is then the order's in 19 of 24 eyes and the bound's in none: 165 to 273 um across as delivered, 186 to 283 um after. With round 1's bed in the graph and the bound 1.0 mm nothing is left standing either and almost nothing more is taken than delivered, but the parts that only that bed carried ran slowly in the delivered networks (45 % of their length below a tenth of their bed's mean speed, where the bed around has 12 to 17 %). The cause of the dead parts: the capillary-free sleeves of arteries (the pattern has no pathway inside a sleeve; the growth engine feeds such tissue from the artery beside it, below the level at which vessels are drawn). That root is not this stage's: it goes to the plan of the blood solve.
- NOBODY HAS BUILT THE TWO MENDS TOGETHER. The plan so far (a decision of the coordinator, open again because of the finding above) was: the removal with the bound 1.0 mm and no bed 0 in its graph, then the ties of bare terminals, then the mended bed with 'revive' off. The other order would lay the mended bed first and let its pieces stay in the graph of the removal, as round 1's bed did in the prototype as delivered. Which order the package takes is the coordinator's decision, and it needs both built and measured with the MENDED bed, not with round 1's.
- Published numbers of healthy eyes to hold holes against, each checked against its paper, with their caveats (they are of pictures, not of graphs; a device's superficial slab is not the superficial bed alone): ${F3}/NOTE_FROM_THE_COORDINATOR_1234.md (and _1116.md). They are yardsticks for a judgement and no targets to fit the pattern to.
${NOTES}
RULES OF THE PATTERN (they must hold after the mend)
A1 the same tissue in every field (field proper and saved margin; concentric, shifted, odd fields). A2 the same bytes from two fresh processes with different PYTHONHASHSEED. A3 a bounded reach, stated as a sum that holds and measured with smaller halos. A4 every vessel on a way from an artery to a vein, no blind end, no island: IN EVERY FIELD. A5 cost and peak memory beside the refined prototype's (a 3 mm field in under 20 s and 1 GB; say what a 6 mm field costs). No generator with a state: every draw is a hash of the eye's key, a stream and whole numbers that name something of the tissue. No lumen from a solve: geometry may not read a pressure or a flow. No order of handling that can change a result.

RULES OF EVIDENCE
- No composite realism score. Each quantity by itself, real or target beside simulated.
- Eyes on which rules may be shaped and numbers set: 6001 to 6008 and 6901 to 6916 (grown eyes lie in ${F3}/build/cache and ${F2}/build/cache; copy them, read only). Eyes for judging, which the builder does not build or look at: 6701, 6702, 6801 to 6804, 6921 to 6936 (the judge of the removal used them: its caches may be copied), and fresh ones that the judge chooses after searching the scratchpad for every seed in use (7101 to 7124 if free). Say for every number of a rule on which eyes it was set.
- No real picture is needed for this stage and none is opened. No ROSE data. Nothing in a sheet but drawings and renderings of simulated networks.
- A judgement of a picture is that of an AI vision model: say so. When you pass on what a colleague found and nobody checked, say that it is unverified. The person who owns the project is 'the owner' and 'they'; an author of a paper is named, never called he or she.

TOOLS AND RULES
- Python: ${PY} script.py  (import interchange as ix: ix.load(prefix) gives nodes, segments, meta). The prototypes run on this pinned copy of the engine (${PIN}/src). They cache grown eyes beside themselves (a module-level CACHE path in grow.py): point it into your own folder. Growing an eye takes a few minutes at nice 15.
- The measuring code of the second judge of round 3: ${JB}/code (README.md first; same_tissue.py, the wiring rows with 'vessels on no way', the rows A1 to K1, the flow solve). The judge of the mended bed added scripts under ${F2}/judge/code; the builder of the removal ${F3}/build/code (gaps.py: the largest gaps and the share of tissue beyond 30, 50, 75 um; the census of dead branches; the rows), its judge ${F3}/judge/code.
- A picture as an instrument would show it, if you want one: ${N}/updates/instrument_try/render_one.py (its head says how it is called; ${F3}/NOTE_FROM_THE_COORDINATOR_1249.md says how to run it and what it is not). Copy it and change the copy; write nothing into the worktree it imports from. A network built with flow has speeds, and slow blood then shows more weakly.
- The machine has four cores and 15 GB of memory that many jobs share; three processes that ran away were killed by the kernel last night. Run every compute at nice 15 (the command above does), ONE process at a time, one thread, no parallel pools; every build as ( ulimit -v 4000000; timeout 900 ... ); no process above 2 GB; every queue resumable. Two queues of network trainings have priority on one core. Do not import torch. A stage that starts again reads its own log.md and continues.
- Disk: about 12 GB free for everything. A grown eye is 11 MB, a 3 mm network 12 MB, a 6 mm network about 40 MB: keep the networks that you deliver and delete what you build for tests when it is measured; keep your folder under 700 MB at any time and say how much it holds at the end.
- Write only under ${F}/ (your own sub-folder: build/ or judge/). Do not edit ${C}/, ${F1}/, ${F2}/, ${F3}/, the judges' folders, the specifications or the repository; copy what you need to change.
- The harness refuses a file named report.md from you: write your findings as findings.md and return them.
- Keep a running log (log.md in your folder) of every hypothesis, what you ran and what came out. Read the clock (date -u) in the same step as every time you write down.
- Notes from the coordinator arrive as ${F}/NOTE_FROM_THE_COORDINATOR_<time>.md: look when you start and about every half hour, and say in your log that you read them.
- Put nothing that identifies a person or this project into any web request.`

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    design_path: { type: 'string' },
    amended_text_path: { type: 'string', description: 'the text of the steps (the removal, the ties, the bed of the nerve fibre layer) as it would stand in the specification under each order, written from the code' },
    the_copy: { type: 'string', description: 'what the one copy is made of, its switches, and what it was held against: which networks of the two earlier stages it gives again, byte for byte or how nearly' },
    decided_on_the_way: { type: 'array', items: { type: 'string' }, description: 'every thing that had to be decided to lay the mended bed BEFORE the removal (what it reads, what happens to its links when a landing goes, what stays in the graph), with the alternatives and why' },
    orders: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          order: { type: 'string' },
          left_on_no_way: { type: 'string', description: 'in what is saved and in the field proper, by field size; blind ends, islands, bare tips of drawn vessels' },
          taken: { type: 'string', description: 'mm per field by bed, and as a share of the superficial bed and of all that is not drawn' },
          holes: { type: 'string', description: 'the largest circle without a vessel, the ten largest deficits and the share beyond 30 um by region, the closed spaces within 1 mm of the fovea, for the superficial bed alone and for the slab that a device calls superficial' },
          blood: { type: 'string', description: 'how the blood runs in what this order keeps and the other takes' },
          rules: { type: 'string', description: 'A1 to A5 for this order, each with what was run' },
        },
        required: ['order', 'left_on_no_way', 'taken', 'holes', 'blood', 'rules'],
      },
    },
    costs_side_by_side: { type: 'string', description: 'the two orders beside each other and beside the pattern as delivered, in plain words, without a recommendation dressed as a fact' },
    for_the_port: { type: 'string', description: 'what a builder of the package needs under each order: the order of the steps, what the removal is given as staying, what the interface of the bed has to hand over, records, tests, what the reference networks lose' },
    networks: { type: 'array', items: { type: 'string' } },
    not_done: { type: 'array', items: { type: 'string' } },
    folder_mb: { type: 'number' },
  },
  required: ['design_path', 'amended_text_path', 'the_copy', 'decided_on_the_way', 'orders', 'costs_side_by_side', 'for_the_port', 'networks', 'not_done', 'folder_mb'],
}

phase('Combine')
const built = await agent(
  `${CONTEXT}

YOUR TASK: build the two mends together in ONE copy of the prototype, in both orders of the two steps, and measure what each order leaves, takes and shows. Work in ${F}/build/.

1. THE COPY (${F}/build/proto): start from the copy that holds the mended bed (${F2}/build/proto) and carry the removal of ${F3}/build/proto into it (its design.md says that it is the prototype's own rule with one number changed, and what its record gains), or the other way round if that is the smaller change: say which and why. One switch for the order:
   - 'after': the removal runs with no piece of bed 0 in its graph; then the ties of bare terminals; then the mended bed, with 'revive' off (and, as a second setting to measure, on).
   - 'first': the mended bed is laid before the removal and its pieces stay in the graph of the removal. The mended bed was built to read the superficial bed as it stands after the removal and what the removal left standing; laid first it reads a bed from which parts will still go. Decide the least that makes this coherent (what the bed reads; what becomes of a link of the bed whose landing the removal takes; whether the bed's own pieces can lie on no way and go; what 'revive' means now) and write every such decision down with its alternative. Every decision a hash or a property of the graph; no generator with a state; no order of handling.
   Keep the bound a parameter (1.0 mm; 0.5 mm gives the earlier behaviour).
2. HOLD THE COPY AGAINST THE TWO STAGES before you measure: with the switches set to what the stage of the mended bed built (order 'after', bound 0.5 mm, its 'revive'), the copy gives that stage's networks again, byte for byte, on three fields; with the bed switched off (its probe without a bed) and the bound 1.0 mm it gives the frozen copy of the removal again on three fields. Where it does not, find out why before anything else.
3. MEASURE BOTH ORDERS on the shaping eyes (all 24 if the time allows, at least the 12 that the stage of the removal ran in full; say which), in the 3 mm field at the fovea, the 4 mm field about (0.5, 0) and the 6 mm field at the fovea, and the 4.5 mm field at the nerve head for four eyes, beside the pattern as delivered (${F3}/build/proto0) and beside the frozen copy of the removal:
   a. what is left on no way, blind ends, islands, bare tips of drawn vessels: in what is saved and in the field proper (the second judge's rows, unchanged);
   b. what is taken, by bed, in mm and as a share;
   c. the holes, by the code of the stage of the removal (gaps.py) and in the terms of the published numbers of the coordinator's note of 12:34: the largest circle without a vessel; the regions farther than 30 um from the nearest centre line (their share, their number per mm2, the mean of the ten largest) in the centre, the four quarters of the ring 0.5 to 1.5 mm, the four of the ring 1.5 to 3 mm and the whole 6 mm field; the closed spaces within 1 mm of the fovea (number, mean area, the largest, how many above 0.03 mm2). Twice: for the superficial bed alone, and for the slab that a device calls superficial as nearly as the layer model lets you cut it (drawn vessels, bed 0, the superficial bed, and whatever of the intermediate bed lies above the lower boundary you take: say which boundary);
   d. the blood, by the second judge's solve: in what one order keeps and the other takes, the share of the length below a tenth of its bed's mean speed, beside the same share for the bed around; and whether the mended bed's links carry such parts as round 1's did;
   e. rules A1 to A5 for each order: the same tissue in two fields (same_tissue.py on real pairs: concentric, shifted, odd), the same bytes from two processes, the reach with smaller and larger halos, the cost.
4. THE TEXT of the steps under each order, written from the code (${F}/build/spec_steps_amended.md), and what a builder of the package needs under each (the order among the steps; what the removal is given as staying; what the interface of the bed, NerveFibreRequest and NerveFibreBed of section 3.6 of the specification, has to hand over or take; the records; the tests; what the reference networks lose).
5. ${F}/build/design.md and the summary the schema asks for: the two orders beside each other and beside the pattern as delivered, in plain words, with what each costs. The choice between them is not yours: give what a choice needs, and say plainly what you did not manage. Deliver the networks of four eyes (3 mm and 6 mm) under each order.`,
  { label: 'both:combine', phase: 'Combine', schema: BUILD_SCHEMA },
)
if (!built) throw new Error('the builder returned nothing (it ended on an error): there is no copy to judge; launch again')
if (args.only_build) return { built }

const JUDGE_SCHEMA = {
  type: 'object',
  properties: {
    findings_path: { type: 'string' },
    stands: { type: 'array', items: { type: 'string' } },
    does_not_stand: { type: 'array', items: { type: 'string' } },
    faults: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['A', 'B', 'C'] }, fault: { type: 'string' }, evidence: { type: 'string' }, remedy: { type: 'string' } }, required: ['severity', 'fault', 'evidence', 'remedy'] } },
    orders_on_fresh_eyes: { type: 'string', description: 'both orders on the judging eyes: left on no way, taken, the holes in both views, the blood, the rules; how many eyes and fields' },
    holes_against_healthy_eyes: { type: 'string', description: 'the holes of each order and of the pattern as delivered against the published numbers, like with like as far as it can be made; what was measured on a graph, on a drawn mask, on a rendered picture' },
    which_order: { type: 'string', description: 'which order a first data set of macular fields should take and what each costs; what would change that reading' },
    fit_for_a_first_data_set: { type: 'string', enum: ['yes', 'yes, in macular fields only', 'yes with named faults to be told to users', 'no'] },
    for_the_owner: { type: 'string' },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['findings_path', 'stands', 'does_not_stand', 'faults', 'orders_on_fresh_eyes', 'holes_against_healthy_eyes', 'which_order', 'fit_for_a_first_data_set', 'for_the_owner', 'not_checked'],
}

phase('Judge')
const judged = await agent(
  `${CONTEXT}

YOUR TASK: judge, independently, the copy of the prototype in which a colleague built the two mends together: ${F}/build/ (design.md, spec_steps_amended.md, proto/, code/, networks/, log.md). Their own summary (nobody checked it): ${JSON.stringify(built)}
You did not build it; assume that it has faults and that its summary says more than its networks bear. Work in ${F}/judge/ (copy what you run; change nothing of the colleague's or of the earlier stages'). By the time you begin, the judge of the removal has reported (${F3}/judge/findings.md): read it; what it found is evidence for you, and what it could only say of round 1's bed you can now say of the mended one.

1. THE COPY IS WHAT IT IS SAID TO BE: with the earlier stages' settings it gives their networks again (try other fields than the colleague did); the switch of the order changes the order and nothing else; every decision that was made to lay the bed first is in the text, and the text is the code (go through spec_steps_amended.md sentence by sentence against the functions).
2. BOTH ORDERS ON EYES THAT NO RULE WAS SHAPED ON (the judging eyes; as many as the time allows, and say how many), in 3 mm, 4 mm and 6 mm fields and at the nerve head: what is left on no way, blind ends, islands, bare tips; what is taken; rules A1 to A5 by your own runs (the same tissue in pairs of fields that the colleague did not use; the same bytes; smaller halos).
3. THE HOLES AGAINST HEALTHY EYES, like with like as far as you can make it: measure both orders and the pattern as delivered in the terms of the published numbers (the coordinator's note of 12:34 in ${F3}/), for the superficial bed alone and for a device's superficial slab, on the graph and on a drawn mask or a rendered picture in which a vessel is as wide as a picture shows it; say which of the published rules would call a hole nonperfusion, how many such holes a field has under each order, and where in the field they lie (near the fovea, nasal, temporal).
4. THE BLOOD: in the parts that one order keeps and the other takes, does blood run as in the bed around or does it all but stand; under the order 'first', do the links of the mended bed carry those parts, and is a bed that carries them still the bed that its own judge found fit.
5. TRY TO BREAK IT: a field in which an order leaves something on no way; a pair of fields with other tissue; a field at the nerve head; an eye with a wide dead branch; a hole that only one order has.
Write ${F}/judge/findings.md and return the summary the schema asks for, with a plain statement of which order a first data set of macular fields should take, what each costs, and what you could not check. No composite score: each number by itself.`,
  { label: 'both:judge', phase: 'Judge', schema: JUDGE_SCHEMA },
)

return { built, judged }
