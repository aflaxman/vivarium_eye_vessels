export const meta = {
  name: 'pattern-both-mends-judge',
  description: 'E37, second agent of the judging stage: the two mends of the capillary pattern together, both orders of the two steps on fresh eyes, on the probe copy that the first agent of the stage made; the builder of a copy was stopped twice and is not started again',
  phases: [
    { title: 'Judge', detail: 'both orders on fresh eyes, the rules of the pattern, the holes in the terms of published healthy eyes, the text against the code; on the probe copy of this stage' },
  ],
}

const ARGS = {
 "scratch": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad",
 "notes": "1. Written by the coordinator at 12:51 UTC on 4 December; stamp your own log by the clock (date -u).\n2. The judge of the removal began at 11:56 UTC and is still at work; it has four notes of mine in octa/round3/dead/ (10:35, 11:16, 12:09, 12:34) and may build both orders with ROUND 1's bed on its judging eyes. Do not wait for it. When its findings exist, read them and say in your log what they change for you.\n3. The stage of the removal ran these eyes in full: 6001 to 6008, 6904, 6906, 6911, 6912; the other twelve shaping eyes have their 6 mm field only. Its worst holes are in eyes 6908, 6910 and 6903 (6 mm field), and in the 3 mm field in eyes 6005, 6911 and 6003.\n4. Aim to return the combine stage within about three and a half hours. If the time does not reach, the order of what is kept: (a) the copy, held against the two stages; (b) both orders on the twelve eyes in the 3 mm and the 6 mm field: left on no way, taken, the largest holes, the same tissue; (c) the blood; (d) the measures in the terms of the published numbers; (e) the 4 mm and the nerve-head fields; (f) the other twelve eyes. Say what was cut.\n5. The machine now: load about 4 on four processors; two queues of trainings alternate on one core; two integrations of package code run tests at nice 15; the judge of the removal builds and measures at nice 15. Plan for everything to take one and a half times as long.\n6. 31 MB of test networks lie in octa/round3/dead/build/tmpnet/ and are not yours to delete."
}

const N = ARGS.scratch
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
const NOTES = ARGS.notes ? '\nNOTES FROM THE COORDINATOR (newer than everything above; where they differ, the notes hold)\n' + ARGS.notes + '\n' : ''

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

// No builder in this script: it was stopped twice (12:57 and 13:17 UTC) and is not started a third time.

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

YOUR TASK. You are the second agent of this stage. The first was at work from 12:57 to about 13:54 UTC and was cut when the worker of the session was restarted; it did nothing wrong, and its work is on disk. Read ${F}/NOTE_FROM_THE_COORDINATOR_1357.md before anything else, then the notes of 13:18 and 13:12 in the same folder.

The stage was planned as the independent judging of a copy of the prototype in which a colleague built the two mends together (${F}/build/). THAT COPY DOES NOT EXIST AND NONE WILL COME: ${F}/build/ holds a few lines of a log and nothing to complete. The first agent of this stage therefore made a probe copy with both mends of its own, ${F}/judge/proto (its scripts: ${F}/judge/code, code_b, code_d), and measured both orders of the two steps with it; its queues were still running at 13:57. You inherit that probe and finish the work: ${F}/judge/log.md says where it stands, ${F}/judge/findings_parts/ holds what is written up, and ${F}/judge/spec_steps_probe.md is the text of the steps written from the probe's code. Do not build another copy. You are not independent of the probe, which is this stage's own: say so in your result, name every number that you take over from the log without measuring it again, and say what an independent check should look at first. Work in ${F}/judge/; change nothing of the earlier stages'.

The judge of the removal has not reported yet (it was cut by the same restart and is at work again): its log is ${F3}/judge/log.md, and ${F3}/judge/findings.md is evidence for you once it exists; what it could only say of round 1's bed you can say of the mended one.

Where the points below say 'the copy', 'the colleague' and 'spec_steps_amended.md', read: the probe copy, the first agent of this stage, and ${F}/judge/spec_steps_probe.md.

1. THE COPY IS WHAT IT IS SAID TO BE: with the earlier stages' settings it gives their networks again (try other fields than the colleague did); the switch of the order changes the order and nothing else; every decision that was made to lay the bed first is in the text, and the text is the code (go through spec_steps_amended.md sentence by sentence against the functions).
2. BOTH ORDERS ON EYES THAT NO RULE WAS SHAPED ON (the judging eyes; as many as the time allows, and say how many), in 3 mm, 4 mm and 6 mm fields and at the nerve head: what is left on no way, blind ends, islands, bare tips; what is taken; rules A1 to A5 by your own runs (the same tissue in pairs of fields that the colleague did not use; the same bytes; smaller halos).
3. THE HOLES AGAINST HEALTHY EYES, like with like as far as you can make it: measure both orders and the pattern as delivered in the terms of the published numbers (the coordinator's note of 12:34 in ${F3}/), for the superficial bed alone and for a device's superficial slab, on the graph and on a drawn mask or a rendered picture in which a vessel is as wide as a picture shows it; say which of the published rules would call a hole nonperfusion, how many such holes a field has under each order, and where in the field they lie (near the fovea, nasal, temporal).
4. THE BLOOD: in the parts that one order keeps and the other takes, does blood run as in the bed around or does it all but stand; under the order 'first', do the links of the mended bed carry those parts, and is a bed that carries them still the bed that its own judge found fit.
5. TRY TO BREAK IT: a field in which an order leaves something on no way; a pair of fields with other tissue; a field at the nerve head; an eye with a wide dead branch; a hole that only one order has.
Write ${F}/judge/findings.md and return the summary the schema asks for, with a plain statement of which order a first data set of macular fields should take, what each costs, and what you could not check. No composite score: each number by itself.`,
  { label: 'both:judge', phase: 'Judge', schema: JUDGE_SCHEMA },
)

return { judged }
