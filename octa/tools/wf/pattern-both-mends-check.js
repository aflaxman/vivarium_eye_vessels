export const meta = {
  name: 'pattern-both-mends-check',
  description: 'E37, the check from outside: the judging stage measured both orders of the two mends of the capillary pattern on a probe copy that it made itself; two checkers who did not make the probe try to refute what it says, one the copy and the rules, one the numbers that decide',
  phases: [
    { title: 'Check', detail: 'two checkers side by side, each trying to refute: the copy and the rules of the pattern; the numbers that decide the order, on eyes that the stage did not build' },
  ],
}

const N = args.scratch
const D = N + '/octa/design'
const R3 = N + '/octa/round3'
const C = R3 + '/combined'
const F2 = R3 + '/nfl2'
const F3 = R3 + '/dead'
const F = R3 + '/both'
const J = F + '/judge'
const JB = R3 + '/judging/anatomy_b'
const PIN = N + '/wt/engine_pin'
const PY = 'PYTHONPATH=' + PIN + '/src:' + D + '/kit SDL_VIDEODRIVER=dummy MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 nice -n 15 /opt/vev/bin/python'
const NOTES = args.notes ? '\nNOTES FROM THE COORDINATOR (newer than everything above; where they differ, the notes hold)\n' + args.notes + '\n' : ''
const JUDGED = args.judged ? '\nWHAT THE JUDGING STAGE RETURNED (its own summary; nobody outside the stage has checked it)\n' + (typeof args.judged === 'string' ? args.judged : JSON.stringify(args.judged)) + '\n' : ''

const CONTEXT = `THE PROJECT
A Python package simulates the development of the blood vessels of the healthy human retina: for one eye (one seed) the arteriole tree and the venule tree in one plane, with calibers down to about 8 um. It is being extended with the capillary beds, the depth of every vessel and a model of an OCT angiography (OCTA) instrument, so that simulated en face OCTA images with exact labels can pre-train machine-learning algorithms. The aim of this stage: healthy eyes, realistic enough for that use.

WHERE THINGS STAND
- The capillary specification, version 3: ${D}/v3/capillaries_spec_v3.md. The pattern of the beds is the refined combined prototype of round 3, ${C}/ (design.md, proto/ with README.txt, networks/, measured.json). It is being carried into the package now, byte for byte, up to a checkpoint. NOTHING OF YOURS GOES INTO THE PACKAGE OR THE REPOSITORY.
- TWO MENDS OF THAT PATTERN WERE BUILT, EACH ALONE, in copies of the prototype: (1) the mended bed of the nerve fibre layer (bed 0), ${F2}/build/ with its independent judge ${F2}/judge/ (fit to replace round 1's bed in macular fields, not at the nerve head); it is laid AFTER the removal of what lies on no way, and its switch 'revive' lets it land on what that removal left standing. (2) The removal of what lies on no way, with its bound raised from 0.5 to 1.0 mm: ${F3}/build/ (proto/ = the frozen copy, which lays no bed 0 at all or round 1's; proto0/ = the prototype unchanged; code/) with its independent judge ${F3}/judge/ (log.md; findings.md when it exists).
- The builder of the removal found that most of what is lost comes not from the bound but from THE ORDER OF THE TWO STEPS: with no bed 0 in the graph when the removal runs, parts of the superficial bed that lay on a way only through bed 0 go. The cause it gives (nobody has checked it): the capillary-free sleeves of arteries, inside which the pattern has no pathway.
- THE TWO MENDS TOGETHER exist in ONE copy only, and no colleague built it: the stage that was to judge such a copy found none (${F}/build/ holds a few lines of a log) and made a PROBE COPY of its own, ${J}/proto (the frozen copy of the removal + the mended bed's nfl.py + a merge of the rest + switches for the order), with its scripts in ${J}/code, code_b and code_d. Two agents worked on that stage one after the other (the first was cut by a restart of the session). The stage measured both orders of the two steps with the probe and wrote ${J}/findings.md (parts under ${J}/findings_parts/), ${J}/spec_steps_probe.md (the text of the steps, written from the probe's code) and ${J}/log.md. THE STAGE IS NOT INDEPENDENT OF ITS PROBE, and says so; its section 7 says what a check from outside should look at first, its section 8 what it took over without measuring again.
- WHAT THE STAGE SAYS (the draft of 15:00 UTC; ${J}/findings.md is the source, read it): a first data set of macular fields should take ORDER AFTER (A): the removal with the bound 1.0 mm and no bed in its graph, then the pattern's ties of bare terminals, then the mended bed with 'revive' off. A leaves nothing on no way in any macular field; it takes about 15 mm of superficial bed per 6 mm field (10 to 21 mm, 1.3 % of that bed) and 5 mm per 3 mm field, none of it within 1 mm of the fovea; in the outer ring of a 6 mm field the largest hole of the superficial bed is then the order's in 7 eyes of 8 (270 um in the mean, 208 to 311, where the pattern as delivered has 226, 200 to 276), and a device's superficial slab holds 11.8 spaces above 0.03 mm2 per field where the delivered pattern has 7.4. ORDER FIRST WITH THE BED STAYING (F) does not keep rule A4 with the mended bed (islands of the bed in the field proper of eyes 6803, 6928 and 6702; a drawn venule of eye 6701 that ends bare at about (0.079, -1.233) mm). ORDER FIRST WITH THE BED'S PIECES AMONG WHAT MAY GO (G) keeps the parts and the look of the delivered pattern, but 37 to 46 % of what only order first keeps all but stands (below a tenth of its bed's mean speed), every such part hangs on links of the bed, and about a third hang on nothing else. The bound 1.0 mm stays under either order.
- The coordinator decides the order from this. The decision goes into the package, so it has to rest on more than the stage's own word: THAT IS WHAT YOU ARE FOR.
${JUDGED}${NOTES}
RULES OF THE PATTERN (they must hold after the mend)
A1 the same tissue in every field (field proper and saved margin; concentric, shifted, odd fields). A2 the same bytes from two fresh processes with different PYTHONHASHSEED. A3 a bounded reach, stated as a sum that holds and measured with smaller halos. A4 every vessel on a way from an artery to a vein, no blind end, no island: IN EVERY FIELD. A5 cost and peak memory beside the refined prototype's. No generator with a state: every draw is a hash of the eye's key, a stream and whole numbers that name something of the tissue. No lumen from a solve: geometry may not read a pressure or a flow. No order of handling that can change a result.

RULES OF EVIDENCE
- You did not make the probe and you did not write its measuring scripts. Assume that the probe has faults and that the findings say more than the networks bear: TRY TO REFUTE. A claim that you could not attack is 'could not check', never 'stands'.
- What you measure, you measure with code of your own wherever a claim rests on the stage's code (its rows, its solve, its hole counter, its table scripts): a second count by the same script is no check. Where you do use a script of the stage or of an earlier judge, say which and why.
- No composite realism score. Each quantity by itself.
- Eyes: rules were shaped on 6001 to 6008 and 6901 to 6916. The stage built 6701, 6702, 6801, 6803, 6928, 6916 and 7113 to 7118. Eyes that NO stage has built with the probe, for your own runs: fresh ones 7119 to 7124 (search the scratchpad for every seed before you take it; grow them yourself) and the judging eyes 6929 to 6936, 6802 and 6804 (the judge of the removal may have grown some: its cache ${F3}/judge/cache may be copied, read only). Say for every number on which eyes it stands.
- No real picture is needed and none is opened. No ROSE data. A judgement of a picture is that of an AI vision model: say so. What you pass on unchecked is named as unverified. The person who owns the project is 'the owner' and 'they'; an author of a paper is named, never called he or she.

A HARD LIMIT, NOT TO BE WORKED PAST
Two agents that read the mended bed's files at length (${F2}/build/proto/nfl.py, ${F2}/build/design.md, ${F2}/build/proto/assemble.py) were stopped by a safeguard of the service. So: do not open those three files, nor the probe's copies of nfl.py and assemble.py, in full or in long stretches. What you need of them you get otherwise: a checksum says whether the probe's nfl.py is the mended bed's file byte for byte; 'grep -n "^def \\|^class "' gives the functions; the probe's own lines are in the diffs against the two stages (field.py, wire.py, beds.py, grow.py: about 70 lines in all), which you may read; and what the code does is seen by running it. If a tool or the service refuses something, do not try another way round it: write down what was refused and return with what you have.

TOOLS AND RULES
- Python: ${PY} script.py  (import interchange as ix: ix.load(prefix) gives nodes, segments, meta). The prototypes run on this pinned copy of the engine (${PIN}/src). They cache grown eyes beside themselves (a module-level CACHE path in grow.py): point it into your own folder. Growing an eye takes a few minutes at nice 15. The probe is run through ${J}/py.sh and built by ${J}/code/jb_build.py (read their heads); COPY the probe into your own folder and run the copy.
- Measuring code that exists (read before you rely on any of it, and prefer your own for what a claim rests on): the second judge of round 3 ${JB}/code (README.md; same_tissue.py; the rows; the flow solve); the judge of the mended bed ${F2}/judge/code; the builder of the removal ${F3}/build/code (gaps.py); its judge ${F3}/judge/code; the stage's own ${J}/code (jb_*.py by its first agent, jc_* by its second).
- The machine has four cores and 15 GB of memory that many jobs share. Run every compute at nice 15 (the command above does), ONE process at a time for you, one thread, no parallel pools; every build as ( ulimit -v 4000000; timeout 900 ... ); no process above 2 GB; every queue resumable. Do not import torch. If you start again, read your own log.md and continue: what is in your folder is yours and is not to be built again.
- Disk: about 9 GB free for everything, and it must not fall below 8. A grown eye is 11 MB, a 3 mm network 12 MB, a 6 mm network about 40 MB: delete a network when it is measured; keep your folder under 300 MB at any time and say how much it holds at the end.
- Write only under your own folder (named in your task). Do not edit ${C}/, ${F2}/, ${F3}/, ${J}/, the specifications or the repository.
- The harness refuses a file named report.md from you: write your findings as findings.md and return them.
- Keep a running log (log.md in your folder) of every hypothesis, what you ran and what came out. Read the clock (date -u) in the same step as every time you write down.
- Notes from the coordinator arrive as ${F}/NOTE_FROM_THE_COORDINATOR_<time>.md: look when you start and about every half hour, and say in your log that you read them. The notes of 13:12, 13:18 and 13:57 were written for the judging stage; they tell you how it came to be as it is.
- Aim to return within about ninety minutes. If the time does not reach, keep the order in which your task lists its points, and say what was cut.
- Put nothing that identifies a person or this project into any web request.`

const CHECK_SCHEMA = {
  type: 'object',
  properties: {
    findings_path: { type: 'string' },
    what_is_mine: { type: 'string', description: 'which code, eyes and fields are your own, and what you used of the stage or of earlier judges' },
    claims: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          claim: { type: 'string' },
          verdict: { type: 'string', enum: ['stands', 'stands with a limit', 'does not stand', 'could not check'] },
          evidence: { type: 'string', description: 'what you ran or read, on which eyes and fields, and what came out, with numbers' },
        },
        required: ['claim', 'verdict', 'evidence'],
      },
    },
    faults: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['A', 'B', 'C'] }, fault: { type: 'string' }, evidence: { type: 'string' }, remedy: { type: 'string' } }, required: ['severity', 'fault', 'evidence', 'remedy'] } },
    order_after_for_a_first_data_set: { type: 'string', enum: ['nothing found against it', 'against it: see faults', 'cannot say'] },
    for_the_coordinator: { type: 'string', description: 'what the decision on the order and the bound should know from your check, plainly' },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_or_stopped: { type: 'string', description: 'anything a tool or the service refused, or "nothing"' },
    folder_mb: { type: 'number' },
  },
  required: ['findings_path', 'what_is_mine', 'claims', 'faults', 'order_after_for_a_first_data_set', 'for_the_coordinator', 'not_checked', 'refused_or_stopped', 'folder_mb'],
}

phase('Check')
const [copy, numbers] = await parallel([
  () => agent(
    `${CONTEXT}

YOUR TASK: THE COPY AND THE RULES. Your folder: ${F}/check_copy/. In this order:

1. THE PROBE'S OWN LINES. Take 'diff -r' of ${J}/proto against ${F3}/build/proto and against ${F2}/build/proto (checksums for the files that should be the same; the hard limit above holds). Go through every line that is the probe's own. Three places act only in order first, so no hold against the earlier stages can show a fault in them: (a) net.bed0_made is set after nfl.lay by counting the pieces that were appended (it relies on nfl.lay appending and never reordering: test that, do not assume it); (b) the two lines 'stays = ...' in wire.prune_dead and wire.prune_dead_as_delivered; (c) wire._bed0_record. Say for each whether it is right, with a test that would fail if it were wrong.
2. THE PROBE IS THE TWO STAGES when it is switched to be: with the settings of the pattern as delivered, of the removal's stage and of the mended bed's stage it gives their networks again, on fields that the stage did NOT use (it used eyes 6001, 6002, 6003, 6004, 6005 in the fields its sections 1 and 1b name). Compare with a comparison of your own, column by column and by bytes.
3. THE ORDER THAT IS PROPOSED (A) KEEPS THE RULES, by counters of your own: A4 (nothing on no way, no blind end, no island, no bare tip of a drawn vessel in the field proper) in 3 mm, 4 mm and 6 mm fields of eyes that the stage did not build; A1 (the same tissue) in pairs of fields that you choose, AMONG THEM THE CASE NOBODY HAS CONSTRUCTED: a part that is dead only because the built box ends, near the saved edge, now that the bound (1.0 mm) is as wide as the halo (1.0 mm). Search for such a field (a part of the superficial bed close to an artery's sleeve near the edge of the box of one field and inside the box of a larger or shifted field), build both and compare what both save. If the rule breaks there, that is the most important thing you can find. A2 (the same bytes from fresh processes with different PYTHONHASHSEED) on one field. A3: say whether a sum for the reach holds under A, and measure with halos of 0.6 and 1.5 mm on a field of your own.
4. WHAT RULES ORDER F OUT, by a counter that is not the earlier judges' rows: the bare tip of eye 6701 at 6 mm and the islands of the bed in eyes 6803 and 6928. Are they what the findings say, and is the cause the one given?
5. THE TEXT IS THE CODE for order A: ${J}/spec_steps_probe.md, the steps as order A runs them, sentence by sentence against the functions of the probe that you may read (field.py, wire.py, beds.py, grow.py; for the bed: what its call is handed and hands back, from the call and from running it). A builder of the package will work from that text: name every sentence that the code does not bear and every thing the code does that the text does not say.
Write ${F}/check_copy/findings.md and return the summary the schema asks for: one entry in 'claims' for each of the five points and for each rule of point 3 (and more where a point holds several claims).`,
    { label: 'check:copy-and-rules', phase: 'Check', schema: CHECK_SCHEMA },
  ),
  () => agent(
    `${CONTEXT}

YOUR TASK: THE NUMBERS THAT DECIDE. Your folder: ${F}/check_numbers/. The findings choose order A over order G by what each costs: what A takes and where; the holes that A leaves; and that what only order first keeps all but stands. Measure these again ON EYES THAT THE STAGE DID NOT BUILD (at least four, six if the time reaches; 3 mm and 6 mm fields at the fovea), with code of your own for everything that a claim rests on. In this order:

1. WHAT ORDER A TAKES, AND WHERE. Build the pattern as delivered (D), order A and order G for each eye and field; compare piece by piece what is saved. Per field: the length of superficial bed that A does not hold and D (or G) does, as mm and as a share of that bed, in how many connected parts, how wide the widest is, and HOW NEAR TO THE FOVEA THE NEAREST LIES (the findings say: none within 1 mm, in any eye). The same for the bed of the nerve fibre layer.
2. THE HOLES, with a counter of your own (do not use gaps.py or jb_holes.py for the count; you may hold yours against them on one field and explain a difference): the largest circle that holds no vessel of the superficial bed, no drawn lumen and no place barred to the bed, in the whole 6 mm field and in the ring 1.5 to 3 mm, under D, A and G; and for a device's superficial slab (drawn vessels, bed 0, the superficial bed and what the layer file puts above the lower edge of the inner plexiform layer, as the stage cut it: read how, and say if you would cut it otherwise) the number of closed spaces above 0.03 mm2 per field on a drawn mask in which every vessel is 15 um wider than its lumen, with a rasteriser of your own. The findings' numbers: largest hole in the outer ring 270 um under A (208 to 311) against 226 (200 to 276) as delivered; 11.8 against 7.4 spaces above 0.03 mm2. The published yardsticks and their caveats: ${F3}/NOTE_FROM_THE_COORDINATOR_1234.md.
3. THE BLOOD. The claim '37 to 46 % of what only order first keeps all but stands, every such part hangs on links of the bed, about a third hang on nothing else' rests on the second judge's solve (${J}/code_b/flow_solve.py: its inflows, and its pressures at the edge of a field) and on ${J}/code/jb_flowstat.py. Read both and say what they assume. Then (a) do one part by hand: eye 6803, the patch about (1.5, 2.0) mm, 0.78 mm across, 39 links: which pieces join it to the rest under G, through which the blood has to pass, and what the solve gives them; (b) on two of your own eyes under G, the share of the length of what only order first keeps that runs below a tenth of its bed's mean speed, beside the same share for the superficial bed around it, with a solve of your own if you can write one in the time (a sparse linear solve of Poiseuille conductances with the edge treated as the second judge treats it AND once with another reasonable treatment of the edge, to see whether the claim hangs on that), else with the second judge's and that said.
4. IS ANY OF IT AN ARTEFACT OF HOW A FIELD IS CUT? One eye: the parts that A takes in the 6 mm field, are they the same parts in a 4 mm field and in a 3 mm field of the same eye where those hold them?
Write ${F}/check_numbers/findings.md and return the summary the schema asks for: one entry in 'claims' for each number of the findings that you measured again, with the stage's value and yours side by side, the eyes, and whether the difference matters for the choice between A and G.`,
    { label: 'check:numbers', phase: 'Check', schema: CHECK_SCHEMA },
  ),
])

const missing = []
if (!copy) missing.push('check:copy-and-rules returned nothing (it ended on an error or was stopped)')
if (!numbers) missing.push('check:numbers returned nothing (it ended on an error or was stopped)')
if (missing.length) log('MISSING: ' + missing.join('; '))
return { copy, numbers, missing }
