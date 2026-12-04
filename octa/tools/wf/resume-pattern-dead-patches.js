export const meta = {
  name: 'pattern-dead-patches',
  description: 'E36: the capillary pattern leaves patches of the superficial bed on no way from an artery to a vein in fields larger than 3 mm; find how often and why, design a rule that leaves none and keeps the same tissue in every field, build it in a copy of the prototype, and have it judged on fresh eyes',
  phases: [
    { title: 'Mend', detail: 'how common and how wide, and which step makes them; candidates measured; one rule built in a copy of the prototype; the amended text written from the code' },
    { title: 'Judge', detail: 'independent: the fault on the eyes where it was found and on fresh eyes, the rules of the pattern, what the mend costs, the text against the code' },
  ],
}

const ARGS = {
 "scratch": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad",
 "notes": "1. Written by the coordinator at 08:40 UTC on 4 December; stamp your own log by the clock (date -u).\n2. Grown eyes that may be copied: octa/round3/nfl/build/cache (6001 to 6008, 6101 to 6104), octa/round3/nfl2/build/cache (6001 to 6008); for the judge only: octa/round3/nfl2/judge/build/cache_shared (6701, 6702, 6801 to 6804) and octa/round3/nfl/judge/build/cache_shared (6701, 6702). Eyes 6901 to 6936 exist nowhere yet.\n3. The second judge's code has a script check_dead_against_flow.py beside its wiring rows (octa/round3/judging/anatomy_b/code): read its README first.\n4. The machine at 08:40: load 4 to 5 on four processors; two queues of network trainings alternate on one core until about 12:30; two builders of the port and two of the instrument run tests at nice 15. Plan for everything to take twice as long; small fields first; grow the new eyes one at a time.\n5. The port of the pattern is at its second wave; its checkpoint is some hours away. The module that will hold this rule in the package is places.dead_branches (specification 9.2, work package H1); the bed of the nerve fibre layer will be called after it. Write for_the_port so that the builder of that later package can work from it and from your amended text alone."
}

const N = ARGS.scratch
const D = N + '/octa/design'
const R3 = N + '/octa/round3'
const C = R3 + '/combined'
const F1 = R3 + '/nfl'
const F2 = R3 + '/nfl2'
const F = R3 + '/dead'
const JB = R3 + '/judging/anatomy_b'
const PIN = N + '/wt/engine_pin'
const PY = 'PYTHONPATH=' + PIN + '/src:' + D + '/kit SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 15 /opt/vev/bin/python'
const NOTES = ARGS.notes ? '\nNOTES FROM THE COORDINATOR (newer than everything above; where they differ, the notes hold)\n' + ARGS.notes + '\n' : ''

const CONTEXT = `THE PROJECT
A Python package simulates the development of the blood vessels of the healthy human retina: for one eye (one seed) the arteriole tree and the venule tree in one plane, with calibers down to about 8 um. It is being extended with the capillary beds, the depth of every vessel and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images with exact labels can pre-train machine-learning algorithms. The aim of this stage: healthy eyes, realistic enough for that use.

WHERE THINGS STAND
- The capillary specification, version 3: ${D}/v3/capillaries_spec_v3.md. The pattern of the beds is the refined combined prototype of round 3, ${C}/ (design.md, proto/ with README.txt, networks/, measured.json). It is being carried into the package now, byte for byte, up to a checkpoint at which the package's networks are held against the prototype's. NOTHING OF YOURS GOES INTO THE PACKAGE OR THE REPOSITORY: what comes of this stage is a rule, tested in a copy of the prototype, that a later work package carries over after that checkpoint.
- THE RULE IN QUESTION: section 3.2, step 11 of the specification, 'What lies on no way goes, by a rule with a bound' (in the prototype: wire.prune_dead and wire._no_blood, called in field.py; parameters prune_reach = 0.5 mm and prune_check_shrink). A strand that is not in the live block (the biconnected part of the graph that holds the edge between a source on the drawn arteries and a sink on the drawn veins) goes when the diagonal of the box of its branch is at most 0.5 mm. A WIDER BRANCH STAYS WHERE IT IS AND IS COUNTED. The specification reports nothing left standing in what is saved in 49 of 50 fields of the development eyes.
- THE FAULT, found by judges on eyes that no rule was shaped on:
  1. Eye 6701 (the second judge of round 3; ${JB}/): an island of the superficial bed, 9 to 10 vessels and 0.67 mm in the 3 mm field, 15 vessels and 1.54 mm in the 6 mm field.
  2. Eyes 6801 and 6803 (the judge of the mended bed of the nerve fibre layer, ${F2}/judge/report.md and report.json, log.md, code/; read its sections on rule A4, on 'revive' and its new faults): in the field proper of a 4 mm macular field the pattern leaves 17 and 34 vessels, 1.13 and 2.77 mm of the SUPERFICIAL bed on no way (patches 0.69 and 0.76 mm across), measured without the bed of the nerve fibre layer. That bed, as mended in ${F2}/build/ (design.md, proto/ with nfl.py), linked to such patches and so hid them (its switch 'revive'), and the blood in them then stands (0.02 and 0.16 mm/s where the bed around has 0.67 and 0.69). By that bed's record 5 eyes of 18 hold such pieces, 3 of them more than 2 mm.
  So rule A4 of the pattern ('every vessel on a way from an artery to a vein, no blind end, no island, in every field') is broken by the pattern itself, in about one judging eye in four, in fields larger than 3 mm. For a data set that is to train methods that is a defect: capillaries that carry no blood give no signal in an OCT angiogram, and here they are drawn, labelled and given a flow of nothing.
- The mended bed of the nerve fibre layer will be called AFTER this removal, with 'revive' off. It is not your subject: build without bed 0, or with round 1's bed as the prototype has it (it 'stays' in the graph of the removal), and say which.
${NOTES}
RULES OF THE PATTERN (they must hold after the mend)
A1 the same tissue in every field (field proper and saved margin; concentric, shifted, odd fields). A2 the same bytes from two fresh processes with different PYTHONHASHSEED. A3 a bounded reach, stated as a sum that holds and measured with smaller halos. A4 every vessel on a way from an artery to a vein, no blind end, no island: IN EVERY FIELD. A5 cost and peak memory beside the refined prototype's (a 3 mm field in under 20 s and 1 GB; say what a 6 mm field costs). No generator with a state: every draw is a hash of the eye's key, a stream and whole numbers that name something of the tissue. No lumen from a solve: geometry may not read a pressure or a flow. No order of handling that can change a result.

RULES OF EVIDENCE
- No composite realism score. Each quantity by itself, real or target beside simulated.
- Eyes on which rules may be shaped and numbers set: 6001 to 6008 (the development eyes) and 6901 to 6916 (grow them; they are new). Eyes for judging, which the builder does not build or look at: 6701, 6702, 6801 to 6804, and fresh ones 6921 to 6936. Say for every number of a rule on which eyes it was set.
- No real picture is needed for this stage and none is opened. No ROSE data. Nothing in a sheet but drawings and renderings of simulated networks.
- A judgement of a picture is that of an AI vision model: say so. When you pass on what a colleague found and nobody checked, say that it is unverified. The person who owns the project is 'the owner' and 'they'; an author of a paper is named, never called he or she.

TOOLS AND RULES
- Python: ${PY} script.py  (import interchange as ix: ix.load(prefix) gives nodes, segments, meta). The prototypes run on this pinned copy of the engine (${PIN}/src). They cache grown eyes beside themselves (a module-level CACHE path in grow.py): point it into your own folder. Grown eyes of earlier stages may be copied read-only: ${F1}/build/cache, ${F2}/build/cache (6001 to 6008 and others), and for the judge ${F1}/judge and ${F2}/judge (6701, 6801 to 6804). Growing an eye takes a few minutes at nice 15.
- The measuring code of the second judge of round 3: ${JB}/code (README.md first; same_tissue.py, the wiring rows with 'vessels on no way', the rows A1 to K1, the flow solve). The judge of the mended bed added scripts under ${F2}/judge/code.
- The machine has four cores and 15 GB of memory that many jobs share; three processes that ran away were killed by the kernel tonight. Run every compute at nice 15 (the command above does), ONE process at a time, one thread, no parallel pools; every build as ( ulimit -v 4000000; timeout 900 ... ); no process above 2 GB; every queue resumable. A queue of network trainings has priority on one core. Do not import torch. A stage that starts again reads its own log.md and continues.
- Disk: about 12 GB free for everything. A grown eye is 11 MB, a 3 mm network 12 MB, a 6 mm network about 40 MB: keep the networks that you deliver and delete what you build for tests when it is measured; keep your folder under 700 MB at any time and say how much it holds at the end.
- Write only under ${F}/ (your own sub-folder: build/ or judge/). Do not edit ${C}/, ${F1}/, ${F2}/, the judges' folders, the specifications or the repository; copy what you need to change.
- The harness refuses a file named report.md from you: write your findings as findings.md and return them.
- Keep a running log (log.md in your folder) of every hypothesis, what you ran and what came out. Read the clock (date -u) in the same step as every time you write down.
- Notes from the coordinator arrive as ${F}/NOTE_FROM_THE_COORDINATOR_<time>.md: look when you start and about every half hour, and say in your log that you read them.
- Put nothing that identifies a person or this project into any web request.`

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    design_path: { type: 'string' },
    amended_text_path: { type: 'string', description: 'the text of step 11 (and of whatever else changes) as it would stand in the specification, written from the code' },
    how_common: { type: 'string', description: 'over the shaping eyes and the three field sizes: how many fields hold a branch left standing on no way, its width, length, bed and what it hangs on; with numbers' },
    why: { type: 'string', description: 'which step of the pattern makes such a branch, shown on cases, not supposed' },
    candidates: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, what: { type: 'string' }, measured: { type: 'string' }, kept_or_not: { type: 'string' } }, required: ['name', 'what', 'measured', 'kept_or_not'] } },
    the_rule: { type: 'string', description: 'the rule that was built, in plain words, with every number and the eyes on which it was set' },
    measured: { type: 'string', description: 'after the mend on the shaping eyes: what is left on no way in 3, 4 and 6 mm fields; what was taken out or added, by bed; the flow in what was made live; the rows of the pattern that moved' },
    rules: { type: 'array', items: { type: 'object', properties: { rule: { type: 'string' }, result: { type: 'string' }, kept: { type: 'boolean' } }, required: ['rule', 'result', 'kept'] } },
    for_the_port: { type: 'string', description: 'what the work package that carries this over has to know: the functions, their order among the steps, what the reference networks lose, the reach and the halo' },
    networks: { type: 'array', items: { type: 'string' } },
    not_done: { type: 'array', items: { type: 'string' } },
    folder_mb: { type: 'number' },
  },
  required: ['design_path', 'amended_text_path', 'how_common', 'why', 'candidates', 'the_rule', 'measured', 'rules', 'for_the_port', 'networks', 'not_done', 'folder_mb'],
}

phase('Mend')
const built = await agent(
  `${CONTEXT}

YOUR TASK: make the pattern keep its own rule A4 in every field, without losing the others. Work in ${F}/build/.

1. HOW COMMON, HOW WIDE. On the shaping eyes (6001 to 6008 and 6901 to 6916), in fields of 3 mm about the fovea, of 4 mm about (0.5, 0) and of 6 mm about the fovea, with the prototype as it is: every branch that step 11 leaves standing on no way, in the built box and in what is saved: its width (the diagonal of its box), its length, its bed, the number of its vessels, and what it hangs on (one node; nodes of arteries only; of veins only; nothing). A table by eye and field, and the distribution of the widths. Use the second judge's wiring rows as the yardstick beside the prototype's own record, and say where the two count differently.
2. WHY. For at least eight such branches of different eyes: which step of the pattern left this part without a way (growth that could not pass a drawn vessel or the rim of the avascular zone; the regression of a bed; the crossing rule; a pathway whose arm or stem was not made; the cut of the built box), shown by building the field with that step's record open, not supposed. A drawing of each.
3. CANDIDATES, each measured on the same fields before one is chosen: (a) a larger reach, with the halo that it then needs and what that costs; (b) a rule that makes a wide dead branch live by a join to a live vessel on its missing side, read from tissue within a stated distance; (c) a mend of the step that makes such branches; (d) whatever else the cases suggest. For each: what is left on no way; what is taken out or added, by bed; whether blood runs in what was made live (the second judge's solve: the share of its length below a tenth of the bed's mean speed, beside the bed around it); rule A1 by same_tissue.py on concentric and shifted fields; the reach as a sum; cost.
4. BUILD THE ONE YOU CHOOSE in a copy of the prototype (${F}/build/proto), with every decision a hash or a property of the graph and no order of handling in it. Then the whole pattern again on the shaping eyes: rules A1 to A5, and the rows of the pattern that the mend could move (the amount of each bed, loop area, closedness, the still share by the solve).
5. THE TEXT: step 11 and whatever else changes, as it would stand in the specification, written FROM THE CODE when the code is frozen, every number with the eyes on which it was set; and what the work package that carries it over has to know.
6. DELIVER networks for the judge: eyes 6001 to 6004 at 3 mm and 6 mm, by the mended copy, and say how to build any other field with it in one command.
Write ${F}/build/design.md and return the summary the schema asks for. Say plainly what you did not manage.`,
  { label: 'dead:mend', phase: 'Mend', schema: BUILD_SCHEMA },
)

const JUDGE_SCHEMA = {
  type: 'object',
  properties: {
    findings_path: { type: 'string' },
    the_fault: { type: 'string', description: 'on eyes 6701, 6801, 6803 and on the fresh judging eyes, before and after: vessels and mm on no way, islands, blind ends, by field size' },
    rules: { type: 'array', items: { type: 'object', properties: { rule: { type: 'string' }, result: { type: 'string' }, kept: { type: 'boolean' } }, required: ['rule', 'result', 'kept'] } },
    what_it_costs: { type: 'string', description: 'what the mend takes out or adds, by bed; the rows of the pattern that moved; blood in what was made live; time and memory' },
    is_the_text_the_code: { type: 'string' },
    new_faults: { type: 'array', items: { type: 'string' } },
    claims_not_reproduced: { type: 'array', items: { type: 'string' } },
    fit_to_carry_over: { type: 'string', enum: ['yes', 'yes, with the faults named', 'no'] },
    verdict: { type: 'string' },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['findings_path', 'the_fault', 'rules', 'what_it_costs', 'is_the_text_the_code', 'new_faults', 'claims_not_reproduced', 'fit_to_carry_over', 'verdict', 'not_checked'],
}

phase('Judge')
const judged = await agent(
  `${CONTEXT}

YOUR TASK: judge, independently, a mend of the pattern's removal that a colleague built: ${F}/build/ (design.md, the amended text, proto/, networks/, log.md). Their own summary (nobody checked it): ${JSON.stringify(built)}
You did not build it; assume that it has faults and that its summary says more than its networks bear. Work in ${F}/judge/ (copy what you run; change nothing of the colleague's).

1. THE FAULT, where it was found and on eyes nobody has built with the mend: eyes 6701, 6702, 6801 to 6804 and eight or more of 6921 to 6936, in fields of 3 mm, of 4 mm about (0.5, 0) and of 6 mm, and one field that holds the nerve head: vessels and mm on no way, islands, blind ends, one-sided parts, by the second judge's rows and by a count of your own, WITHOUT the bed of the nerve fibre layer, before the mend (the prototype as it is) and after.
2. THE RULES A1 to A5 on those eyes: same_tissue.py both ways on concentric, shifted and odd fields, in what is saved and in the field proper; the same bytes from fresh processes with other hash seeds; the reach measured with halos smaller than the default, and the stated sum held against the code; time and peak memory.
3. WHAT THE MEND COSTS: what it takes out or adds by bed, and where; the rows of the pattern beside the prototype's (the amount of each bed, loop area, closedness, bare places); the blood in whatever was made live, by the second judge's solve, beside the bed around it. Does a join that the mend makes look like a capillary of its bed in a drawing of the graph (an AI vision model's look), or like a mend?
4. THE TEXT against the code, statement by statement and number by number: built as written, do three fields have the delivered bytes?
5. TRY TO BREAK IT: fields whose edge cuts a patch; an eye with a large avascular zone and one with a small one; the edge of the tissue; a field of 12 mm in tiles if the machine allows.
Write ${F}/judge/findings.md and return the summary the schema asks for. No composite score: each number by itself.`,
  { label: 'dead:judge', phase: 'Judge', schema: JUDGE_SCHEMA },
)

return { built, judged }
