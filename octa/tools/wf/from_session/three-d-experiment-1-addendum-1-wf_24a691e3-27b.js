export const meta = {
  name: 'three-d-experiment-1-addendum-1',
  description: 'Addendum 1 to the fixed protocol of experiment 3D-1: answer the reader\'s findings 9 to 17, which never reached the protocol\'s author, and set the ranges of the depth physics from the verified numbers of the raw research volume; an independent reader attacks the draft; then the addendum is fixed with its own digest',
  phases: [
    { title: 'Write', detail: 'the draft of addendum 1: findings 9 to 17 and the measured ranges' },
    { title: 'Attack', detail: 'an independent reader tries to break the draft and holds it against the protocol and the measurement' },
    { title: 'Fix', detail: 'every finding answered; the addendum takes its place beside the protocol with its digest' },
  ],
}

const N = args.scratch
const E = N + '/three_d/exp1'
const P = E + '/protocol'
const WORK = P + '/addendum_work'

const COMMON = `CONTEXT
A research software project simulates the blood vessels of the human retina and OCT angiography (OCTA) pictures of them. Its first experiment in three dimensions, 3D-1 (lumen and vessel kind for every voxel; a simulated stage S now, a real stage R later), has a protocol that was fixed in writing before any training: ${P}/protocol.md, version 2, SHA-256 ${args.protocol_sha256}. THAT FILE IS NOT CHANGED BY ANYBODY. A later change is an addendum beside it with its own digest. This run writes ADDENDUM 1. Nothing has been trained and no volume for training has been made; a builder is writing the volume maker from version 2 while you work, and a harness follows.

WHY AN ADDENDUM IS NEEDED, two reasons:
(A) An independent reader attacked version 1 of the protocol and returned seventeen findings. By a fault of the hand-over only findings 1 to 7 (and the statement of finding 8) reached the protocol's author; version 2 answers those and amendment A10. FINDINGS 9 TO 17 ARE NOT ANSWERED (the protocol says so in its appendix A and section 11). The reader's full text: ${WORK}/reader_findings_in_full.json (verdict, findings with severity, where, what, how_shown, fix; rules_that_cannot_fail_or_cannot_pass; probes_run). The author's answer to what did arrive: ${WORK}/author_answer.json. The reader's probes: ${P}/attack.
(B) The protocol's families of depth physics are declared assumptions with ranges. Since it was written, the one raw research OCT volume on this machine was measured for exactly these forms, and a second reader derived the numbers again with code of its own: ${N}/three_d/depth_forms/measure/depth_forms.md (the measurement), ${N}/three_d/depth_forms/verify/depth_forms_check.md (the second derivation: READ IT WHOLE; where the two differ, the second derivation's reading holds), and both summaries in ${N}/three_d/depth_forms/results_from_journal.json. In short, as the second derivation leaves it: a tail divided by the structure keeps 0.83 to 1.00 of the vessel's excess for 100 um under vessels of 25 to 60 um and 0.50 to 0.75 on the bright outer band; its fade length is 380 um to none (the protocol: 15 to 400 um, or none with probability 0.2; the fixed family 100 um); the tail weight lies above the protocol's range in the first 100 um for vessels under 45 um and, for one kind of angiography value, below it on the bright band; the axial width of a capillary's signal is about 30 um (27.5 to 36) for a spectrum split in four and 13 to 17 um for the other kinds (the protocol: 9 to 27 um); the static noise of two neighbouring 12.5 um samples correlates by rank with 0.40 to 0.49 over a layer for the split spectrum (0.33 in dim tissue, 0.58 from 20 dB, 0.77 on the bright band; 0.08 to 0.30 for a ratio), and rows that hold no tissue at all already give 0.32 (split), 0.04 (ratio), 0.10 (complex): so 'noise drawn anew for every sample' is outside what a split-spectrum value can produce, and check C2's limit of 0.5 is at its edge for real tissue; the grain of a tail between neighbouring samples is 0.07 to 0.38 (0.72 on the bright band) and is the estimator's own grain; G of 5 to 40 um and C1's limit of 0.95 hold with room. THE VOLUME IS A CUSTOM 1040 nm RESEARCH SYSTEM, NOT A CLINICAL DEVICE: its numbers are held against RANGES OF ASSUMED FORMS only. No number of a preset of the instrument moves (decision D20 of the instrument's specification), and nothing but numbers of that volume is used or passed on (citation: Jie, Ruiz Lopera, Bouma, Uribe-Patarroyo 2026, figshare, doi:10.6084/m9.figshare.30334420.v1).

ALSO READ: ${E}/COORDINATOR.md (twelve amendments of the project's coordinator, A1 to A12; A10 is what the last 2D experiment taught about training from scratch; A12 says that every range stands in one table of the volume maker, that the noise's correlation along depth is a parameter, that addenda hold over the protocol, and that no cache of volumes is made before the coordinator names the addenda in force). The plan behind the experiment: ${N}/three_d/results_from_journal.json, key "judge:plan".

WHAT THE COORDINATOR WANTS OF ADDENDUM 1 (a frame, not the text; where a number is yours to set, set it and say on what it rests):
1. Every finding 9 to 17 is answered as the author answered 1 to 8: changed (with the new text of the rule), or left with the reason, or refuted by a measurement. A finding of severity 'breaks a reading' is never left standing; these nine are 'weakens a reading' or 'wording', and several name rules that cannot pass or cannot fail as written (C2 for the random and the held family; S3; the 2D references; refutation (a) against 2D-P; what is left open to be chosen after numbers are known). The reader's proposals are proposals: take the one that mends the fault at the least cost in hours, and count the hours.
2. The ranges of the random family are widened so that they contain what stands of the measurement WITH ROOM, and keep the protocol's shorter fades and narrower widths inside them, because a clinical device may differ from this research system in either direction. The fixed family takes values inside what was measured (a fixed physics that the one real volume contradicts is a straw man). The held family stays a test of forms that training never draws.
3. The noise gets the correlation between neighbouring depth samples as a drawn number with a fall along depth, in a range that contains 0 (the protocol's value) and what was measured for the three kinds. Check C2 is restated so that real noise as measured passes and 'one pattern through a zone' (the stack as built: 0.86 to 0.99 at every distance) fails: think of a bound on neighbours and a bound some samples apart, and show on numbers that it tells the two apart.
4. Every changed number names the measured number it rests on, its interval, the kind of angiography value, and the sentence that the system is not a clinical device. Nothing is fitted: a range is a declared assumption that was held against one volume.
5. The addendum says what it does to the readings S1 to S5 and R1 to R3 (nothing, or what), to the cost in hours, and to the builders: a section 'For those who build' with the exact new numbers in the names of the protocol's section 12, so that the table of the volume maker and the harness can be changed by copying.
6. It does not touch what version 2 fixed unless a finding or a measured number requires it, and it says for each such place which sentence of version 2 it replaces.

RULES
- Plain words, short sentences. Every number says where it comes from. What is measured, what is inferred and what is assumed are kept apart. A text ends with what was checked and what was not.
- Stage S reads nothing real; the addendum uses numbers of the raw research volume only as said above. No real picture, array or profile is opened by this run; the folders ${N}/octa/eval/runs and ${N}/octa/round3/nfl2 and every results file of an experiment stay closed.
- Probes on the simulated eyes are allowed where a number is needed (scratch scripts under ${WORK}; instrument at ${E}/src_octa/src with /opt/vev/bin/python -B; the truth raster at ${E}/truth). The machine is shared: nice -n 15, at most two threads, one heavy process at a time, ( ulimit -v 6000000; timeout 300 ... ). Kill nothing that is not your own. Foreground sleep is blocked.
- Read the clock (date -u) in the same step as any time you write. No word about how the work was organised goes into the addendum (no 'agent', 'workflow', no names of AI products).
- Write nothing under ${E}/volumes, ${E}/harness, ${E}/truth or ${E}/gate, and do not change ${P}/protocol.md or its digest file.
- A hard limit, not to be worked past: if a built-in safeguard of the service stops or refuses something, do not try another way round it; say what was refused in your result.`

const WRITE_SCHEMA = {
  type: 'object',
  properties: {
    draft_path: { type: 'string' },
    in_three_sentences: { type: 'string' },
    findings_answered: { type: 'array', items: { type: 'string' }, description: 'findings 9 to 17, each with what was changed or why nothing was' },
    ranges_changed: { type: 'array', items: { type: 'string' }, description: 'each range or bound: the old number, the new one, and the measured number it rests on' },
    checks_restated: { type: 'array', items: { type: 'string' } },
    effect_on_readings: { type: 'string' },
    effect_on_cost: { type: 'string' },
    probes_run: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['draft_path', 'in_three_sentences', 'findings_answered', 'ranges_changed', 'checks_restated', 'effect_on_readings', 'effect_on_cost', 'probes_run', 'not_checked'],
}

const ATTACK_SCHEMA = {
  type: 'object',
  properties: {
    verdict: { type: 'string', description: 'one of: stands as written; stands after the fixes listed; must be rewritten' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          severity: { type: 'string', description: 'breaks a reading / weakens a reading / wording' },
          where: { type: 'string' },
          what: { type: 'string' },
          how_shown: { type: 'string' },
          fix: { type: 'string' },
        },
        required: ['severity', 'where', 'what', 'how_shown', 'fix'],
      },
    },
    findings_of_the_first_reader_still_open: { type: 'array', items: { type: 'string' } },
    ranges_that_do_not_hold_the_measurement: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['verdict', 'findings', 'findings_of_the_first_reader_still_open', 'ranges_that_do_not_hold_the_measurement', 'not_checked'],
}

const FIX_SCHEMA = {
  type: 'object',
  properties: {
    addendum_path: { type: 'string' },
    sha256: { type: 'string' },
    fixed_at: { type: 'string' },
    answered: { type: 'array', items: { type: 'string' } },
    not_taken: { type: 'array', items: { type: 'string' } },
    for_those_who_build: { type: 'array', items: { type: 'string' }, description: 'the exact new numbers and rules that the volume maker, the harness and the gate must take, in the names of the protocol\'s section 12' },
    effect_on_cost: { type: 'string' },
    for_the_owner: { type: 'array', items: { type: 'string' }, description: 'two or three plain sentences on what the addendum changes and why, safe to pass on' },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['addendum_path', 'sha256', 'fixed_at', 'answered', 'not_taken', 'for_those_who_build', 'effect_on_cost', 'for_the_owner', 'not_checked'],
}

phase('Write')
const draft = await agent(`${COMMON}

YOUR TASK: WRITE THE DRAFT OF ADDENDUM 1. The file: ${WORK}/addendum_1_draft.md (a draft binds nobody; it is NOT written to ${P}/addendum_1.md).
YOU ARE THE SECOND WRITER: a first one worked from 02:27 to about 02:50 UTC on 5 December and was cut by a restart of the machine. Its draft lies at that path (about 50 KB, last written 02:49), with probes under ${WORK}/probes and a note ${WORK}/NOTE_FROM_THE_COORDINATOR_0252.md. Nobody has read it. Copy it to ${WORK}/addendum_1_draft_of_the_first_writer.md, read it whole, hold it against the sources yourself as the task below asks, keep what is sound, finish what is missing, and say in your result what you took over and what you wrote anew.
Read first, whole: the protocol version 2 (it is long; its sections 2.4 to 2.8, 3.4 to 3.7, 4, 5, 7, 8, 11, 12 and appendix A are the ones you change or lean on), the reader's findings 8 to 17 with the list 'rules that cannot fail or cannot pass', the author's answer (so that you know what version 2 already did, among it the answer to finding 8 from its statement alone: hold it against the reader's full finding 8 and say whether it is enough), and the second derivation of the raw-volume numbers.
Then write the addendum in this order:
1. A head: what it is an addendum to (version and digest), why (the two reasons), the time (read the clock), the sentence that nothing was trained and no volume for training was made when it was written.
2. Part A, the findings 8 (as far as open) to 17, each: the reader's point in one sentence; changed, left or refuted; the new text of the rule with its section of version 2 and the sentence it replaces; the cost in hours where there is one. Where the reader proposed a probe that you can run in a few minutes on the simulated eyes, run it.
3. Part B, the depth physics: a table with one row per range or bound of sections 2.4 to 2.7 (random family, fixed family, held family, checks C1 to C5): version 2's number; what the raw volume gave (the second derivation's number with its interval, by kind of angiography value); the new number; one sentence of reason. Then the new rule for the noise's correlation along depth (how it is drawn, how it falls with distance, how the largest value over a zone keeps the chain's law) and the restated check C2 with numbers that show it passes for real noise as measured and fails for one pattern through a zone. Say which kind of angiography value the first device stands for and why the range still holds all three.
4. What the addendum does to the readings S1 to S5 and R1 to R3, sentence by sentence where a reading changes.
5. The cost again, as a table of hours with what was added.
6. 'For those who build': the exact new numbers and rules in the names of the protocol's section 12.
7. What was checked and what was not.
Return the summary asked for. About thirty-five minutes.`, { label: 'add1:write', phase: 'Write', schema: WRITE_SCHEMA })

if (!draft) {
  log('NO RESULT from add1:write; there is no addendum')
  return { lost: ['add1:write'], draft: null, attack: null, fixed: null }
}
log('draft written: ' + draft.ranges_changed.length + ' ranges, ' + draft.findings_answered.length + ' findings')

phase('Attack')
const attack = await agent(`${COMMON}

YOUR TASK: TRY TO BREAK THE DRAFT OF ADDENDUM 1 BEFORE IT IS FIXED. You did not write it. The draft: ${WORK}/addendum_1_draft.md. Its author's summary: ${JSON.stringify(draft).slice(0, 7000)}
Read the draft whole, the parts of protocol version 2 that it changes, the first reader's findings 8 to 17 in full, and the second derivation of the raw-volume numbers in full. Scratch scripts of your own go under ${WORK}/attack. Then:
1. THE FIRST READER'S FINDINGS: is each of 9 to 17 (and what was open of 8) mended, or left with a reason that holds? List what is still open. Does a new rule that mends one of them open another door (a reading that can now pass without the thing it claims, or fail although it is true; something left to be chosen after numbers are known)?
2. THE RANGES: does each new range contain what the second derivation says stands, with room, for all three kinds of angiography value, and does it keep the protocol's earlier values inside? Is any range now so wide that a family holds scans no device could give and the training is wasted on them (say what share of draws)? Does the fixed family sit inside what was measured? Is the held family still different from the random one in forms that training never draws?
3. THE NOISE AND C2: does the restated check pass for real noise as measured in every zone and kind (also on the bright band, 0.77) and fail for one pattern through a zone? Does the drawn correlation keep the largest value over a zone at the chain's law (ask for the argument, and try it with a small simulation of your own)? Can a network read the answer off the noise's correlation?
4. C1, C3, C4, C5 as restated or left: can each still fail and still pass?
5. THE COST: do the hours add up by the timed step, with what was added?
6. THE TERMS: does the addendum pass on anything of the raw volume but numbers with the citation, and does it say that the system is not a clinical device wherever a number of it sets a range? Does it move a number of a preset of the instrument (it must not)?
7. FOR THOSE WHO BUILD: could a builder change the table of the volume maker and the harness from that section alone, by copying? Name every number that is missing or stands twice with two values.
Give every finding its severity, its place, how you showed it, and the fix. Change nothing in the draft: its author answers you. About thirty minutes.`, { label: 'add1:attack', phase: 'Attack', schema: ATTACK_SCHEMA })

if (!attack) {
  log('NO RESULT from add1:attack; the draft stays a draft and binds nobody')
  return { lost: ['add1:attack'], draft, attack: null, fixed: null }
}
log(`attack: ${attack.verdict}; ${attack.findings.length} findings`)

phase('Fix')
const fixed = await agent(`${COMMON}

YOUR TASK: ANSWER THE READER AND FIX ADDENDUM 1. You take the part of its author. The draft: ${WORK}/addendum_1_draft.md (keep it as it is; work on a copy). THE READER'S FINDINGS ARE IN A FILE, IN FULL, SO THAT NOTHING IS CUT THIS TIME: write them there first from the text below if the file does not exist yet, then read the file: ${WORK}/attack/reader_of_the_addendum.json. The reader's result: ${JSON.stringify(attack)}
1. For every finding: change the text so that the fault is gone, or say why it stands; a finding of severity 'breaks a reading' is never left standing without a change or a measurement that refutes it. Every entry of 'findings_of_the_first_reader_still_open' and of 'ranges_that_do_not_hold_the_measurement' is mended. Where a small probe on the simulated eyes settles a point, run it.
2. Add an appendix 'What a second reader found in the draft of this addendum, and what was changed', finding by finding.
3. See that the section 'For those who build' holds every new number once, in the names of the protocol's section 12, and that it says which addenda are in force (this one).
4. Write the finished text to ${P}/addendum_1.md, with the time in its head (read the clock). Compute its SHA-256 and write ${P}/addendum_1.sha256 (the digest, the file name, the time, and the digest of the protocol it belongs to: ${args.protocol_sha256}). After that the file is not changed by anybody; a later change is addendum 2.
5. Do NOT write ${P}/READY_FOR_THE_CACHE.md: that file is the coordinator's.
Return the summary asked for, with two or three plain sentences for the owner on what the addendum changes and why. About twenty-five minutes.`, { label: 'add1:fix', phase: 'Fix', schema: FIX_SCHEMA })

if (!fixed) {
  log('NO RESULT from add1:fix; there is no fixed addendum')
  return { lost: ['add1:fix'], draft, attack, fixed: null }
}
log('addendum 1 fixed: ' + fixed.sha256)
return { lost: [], draft, attack, fixed }
