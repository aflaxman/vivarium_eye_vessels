async function __wf(agent, parallel, pipeline, phase, log, args, budget, workflow) {
const meta = {
  name: 'three-d-2-step-0-text',
  description: 'Write, attack and mend the text that fixes the first step of the second 3D test (a count on package eyes and one long training) before anything of it is built or run',
  phases: [
    { title: 'Write', detail: 'one author writes the text of the step from the judged design and the coordinator\'s rules' },
    { title: 'Attack', detail: 'two readers attack it apart: can it be run to the letter, and does it let anything in that it must not' },
    { title: 'Mend', detail: 'a third hand mends the text from both lists and says what it did not take' },
  ],
}

const N = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad'
const E = N + '/three_d/exp1'
const X = N + '/three_d/exp2_options'
const S = N + '/three_d/exp2/step0'
const SEEDS = N + '/three_d/seeds'

const COMMON = `
WHERE THIS STANDS. This project simulates the vessels of the human retina and an OCTA instrument that pictures them. Its owner expects simulated data to matter most for 3D tasks, where people can hardly label the truth. A first 3D experiment, 3D-1, ran to its end on 6 December 2026 and DECIDED NOTHING: its fixed rule gave a verdict only for a network whose training loss fell by less than 5 % when the training was doubled, and the main network's fell by 5.3 % at both doublings. Options for a second experiment were designed by three designers, attacked by two reviewers and judged; the owner has them as one page and has not answered yet. The coordinator's default, which the owner was told: ONLY THE FIRST STEP of the judged design is taken, a step that fixes no protocol and reads no test eye. This run writes the TEXT of that step, so that it is fixed in writing before anything of it is built or run. Nothing is built, grown, rendered or trained in this run.

THE STEP, AS THE JUDGE DESIGNED IT (${X}/memo/judgement.md, section 3, the paragraphs 'Eyes', 'First, before any protocol' and 'Built first'; read them): the eyes that are no test eyes are grown from the package's capillary code at one commit; the voxels that the score U rests on ('class voxels under another vessel that the scan could show') are counted on them; the checks of the volume maker are run in both families of depth physics; one training of the main arm R (depth physics drawn at random for every scan) of 16,000 steps is scored every 1,000 steps on development eyes; and the step says what a training step costs today. Fixed before it runs: what stops the plan, and what calls for the longer form of the experiment.

THE COORDINATOR'S RULES FOR THE STEP (they are decided; the text carries them and may not weaken them; where the text needs more than they say, the author proposes and marks the proposal as a proposal):
(1) Only arm R is trained: one run of 16,000 steps, with a training seed of its own that the later test will not use.
(2) No hand-written rule (the seven rules without learning of 3D-1) is scored on any package eye in this step, no second arm is trained, and nothing that the step prints or writes is a difference between two arms or between an arm and a rule. The step may print the level of R's own scores on development eyes.
(3) No test eye exists in this step. Test eyes of the second experiment will be named later, from the digest of its fixed protocol; the step does not grow, draw the anatomy of, or otherwise look at any seed of the range that the register of seeds sets aside for test eyes.
(4) Eyes: grown by the package at the merge commit 8afc4d2 (the capillary code joined with the instrument; a worktree at that commit stands at ${N}/wt/eyes_8afc4d2 and is never moved to another commit; read only), 3 mm at the fovea. Volumes: by the volume maker of 3D-1, unchanged, on its frozen copy of the instrument (${E}/volumes and ${E}/src_octa), and truth by the scratch truth of 3D-1 (${E}/truth); the maker's digest is recorded and held. The preset is angiovue_3mm, which carries a notice of its own: numbers made with it may be reported, and no picture, array or label made with it goes to the owner or to anything public.
(5) The seeds of the step come from the register of seeds (${SEEDS}/register.json and ${SEEDS}/seeds_register.md, last section 'Free for a new experiment'), and the coordinator has taken its proposal: training eyes from 558001 to 558200; eyes for thresholds and for development from 385001 to 385100, without 385035 and 385090 (two counts of rows in old records have these digits, and no number of a record is to be mistaken for an eye); tube fields from 366001 to 366050 (this step makes none); the seed of a scan is 100 e + q, the rule of 3D-1 unchanged, so that its maker runs as it is. The thousand 444001 to 444999 is kept for the test eyes of the later experiment, whose seeds will be worked out from the digest of its protocol: the step touches no number of it. The training seed of the long run is 90, which no run has used and no design proposes for the test. The text names every seed it takes, lowest numbers first, and says that they are entered into the register on the day the text is fixed.
(6) The lines of the later experiment are not chosen in this step. The default that the owner was given stands in writing: on the score U, an agreement from 0 to 1, a gain of more than 0.05 over the best rule is 'clearly more', and one of 0.02 or less 'no more than a rule'. The step quotes them as that default and reads nothing against them.
(7) Pace: the step's training runs at nice 5 with two threads, ahead of all other work on the machine, and only while no other training runs; everything else of the step at nice 15. The machine has 4 processors and about 15 GB of memory shared with other runs; the floor is 8 GB of free disk on the machine, and the step has a bound of its own on the size of its folder, which the text names.
(8) 3D-1 is frozen: nothing under ${E} is changed, moved or run in place. What the step needs of it is copied into the step's own folder with the SHA-256 of the copy held against the original; a copy that has to be changed gets a new name, and the change is written down with its reason.
(9) What ends the plan and what calls for the longer form are fixed in the text as rules with numbers, each with where the number comes from; a number that is a judgement is called a judgement.
(10) Every time written into a file is read from the clock in the command that writes it. No sentence says how the work was organised.

WHAT IS KNOWN, AND WHERE (read what you need; these are open):
- The judged design: ${X}/memo/judgement.md (section 3; section 5 'Not known'). Its hours: ${X}/memo/cost.py and cost.json.
- What the last check told the coordinator: ${X}/check.json (keys 'points_left' and 'for_the_coordinator').
- What the package can supply, measured on one package eye: ${X}/package/what_it_can_supply.md (sections 1.2, 1.5, 3.3, 3.4, 4, 5.2). One package eye had 5,382 voxels in the base of U where the eight prototype fields of 3D-1 had 8,900 to 12,823; the maker of 3D-1 read a package network as it stands on its frozen copy of the instrument and stops on today's instrument.
- How the networks of 3D-1 trained: ${X}/dynamics/how_they_trained.md (its 'In short' and section 9). What a successor must see of the pilot: ${X}/pilot/what_a_successor_must_see.md ('In short').
- The fixed texts of 3D-1: ${E}/protocol/protocol.md (2.1 to 2.7 the data and the checks C1 to C4; 3.4 'under another vessel'; 3.6 the scores; 4.2 the network, its training and its thresholds; 12 'For those who build'), ${E}/protocol/addendum_1.md and addendum_2.md, ${E}/COORDINATOR.md (amendments; A10 and A15 bear on this step), ${E}/DISCLOSURES.md.
- The code of 3D-1 (read; change nothing; run nothing in place): ${E}/truth, ${E}/volumes, ${E}/harness/*.py (data.py, nets.py, scores.py, evaluate.py, run_queue.py, make_cache.py, gate.py and their tests).
- Why 3D-1 had a guard at all (the coordinator read the source that amendment A10 names; it lies in a folder that is closed to you): in the earlier 2D tests an arm that had not finished training made gains unreadable, so 'trained out' was asked of every arm that a difference is read from, by a rule fixed before the first training. That source gives NO reason for the number 0.95; the line was set in 3D-1's protocol without one.

WHAT 3D-1 MAY BE USED FOR. Its scores are pilot information from an experiment that decided nothing: a spread, a time, a count, a size without its sign. No sentence of yours tells a difference between two arms of 3D-1, or between an arm and a rule, as a finding, a trend or a hint, and none uses such a difference to forecast a result. Its two test eyes, 6007 and 6008, are spent.

CLOSED, DO NOT OPEN, LIST OR SEARCH INSIDE: ${N}/octa/round3, ${N}/octa/eval, ${N}/octa/data, ${N}/three_d/exp1_kept, ${N}/three_d/depth_forms, and inside ${E}/harness the folders cache, cache_few, runs_trial, kept_for_the_record, every folder named answers_own or test_answers_own, and the file rules_trial.log. In ${E}/harness/runs you may read trained_out.json, queue.log and the log.jsonl of a run (losses and times of trainings); you do not open scores.json, scores_second.json, a record.json or anything under makings or rules. Nothing in ${E}/reading is run or changed.

RULES OF THIS RUN. You change no file outside ${S}. You build no code of the step, grow no eye, make no volume, train nothing, score nothing; a small read-only command to look something up (a line count, a digest, a grep) is fine. Python is /opt/vev/bin/python; run it with -I -B. If the tool that writes files refuses a file name, write the file with a small Python script and say so in your result; never leave a result out silently. Plain words, short sentences; the text will be read by people who build it and by an owner who was not there.
`

const RESULT_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    in_three_sentences: { type: 'string' },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'in_three_sentences', 'for_the_coordinator', 'refused_by_a_safeguard'],
}

phase('Write')
const written = await agent(`You write the text that fixes the first step of the second 3D test.
${COMMON}
YOUR TEXT: ${S}/draft/text_of_step_0.md (make the folders). It is a text to be fixed by its digest, so every sentence is one that a builder can carry out or a reader can check. Write it in this order:
1. What the step is for, in five sentences, and what it is NOT (no protocol, no test eye, no rule scored, no difference printed, no line chosen).
2. Inputs held by digest: the commit of the grower; the maker of 3D-1 with its digest (find how 3D-1 records it: ${E}/volumes and ${X}/package/what_it_can_supply.md, 3.4); the frozen copy of the instrument; the scratch truth; the harness files that are copied, each with what may change in the copy and what may not.
3. Eyes and seeds: how many eyes train, set thresholds and serve development (the judge's numbers), each seed by its number from the register's free ranges; the field; how an eye is grown and how it is shown that growing it twice gives the same bytes; what is recorded of each eye.
4. Volumes: which eyes get how many scans in which family of depth physics (the judge's design counts 136 volumes in 22 fields for this step: say how they add up, or say why your count differs), the rule for the seed of a scan, and what the maker's checks C1 to C4 are run on.
5. The count: exactly which numbers are counted on every eye (the base of U by the definition of the protocol's 3.4, and the other counts of the table in section 1.5 of the package note), on which grid, by which code.
6. The long run: arm, steps, seed, the windows of the loss, what a 'look' is (every 1,000 steps: the loss on the fixed windows; thresholds set on the threshold eyes by the rule of the protocol's 4.2; then R's own U and L on the development eyes in the held family), and how a look is made without changing the training (3D-1's training keeps no weights inside a run: say what the copy of the harness has to do, and how it is shown that a run with looks trains to the same weights as a run without).
7. What ends the plan, as rules with numbers: at least (a) a family that fails a check of the maker on package eyes, and (b) too few voxels in the base of U. For (b) propose the rule and say where its number comes from; nobody has measured how the spread of U between eyes grows as the base shrinks, so say plainly what is judgement. Also say what does NOT end the plan.
8. What calls for the longer form (the judge proposes: R's own U on the development eyes moves by more than 0.03 between 8,000 and 16,000 steps; keep it or propose another with your reason), what the step says if the curve is not monotone, and that the choice between the forms is the owner's.
9. What the step writes and what it prints, file by file, and what it must never write or print.
10. Cost and pace: machine hours part by part from the times of 3D-1's queue (${X}/memo/cost.json and the queue log), what they become without priority, the disk the step keeps and its bound.
11. What has to be built, as a list for builders, and the gate that has to pass before the long run starts (the digests, a short rehearsal run with two looks, the proof that no seed of the test range was touched, the disk).
12. How this step answers amendment A10 of 3D-1 (it reads scores of development eyes; say why that chooses no number of steps and no weights for a test, or say that it does not answer it).
13. What the step cannot show, and what stays not known after it.
Where the judged design, the coordinator's rules and the files disagree, the rules win, then the files; say each such place in your result. Also write ${S}/draft/write.json with {"written_utc", "text", "words", "numbers_and_where_each_comes_from": [...], "proposals_of_mine": [...], "places_where_sources_disagree": [...], "not_known": [...]}.`, { label: 'write', phase: 'Write', schema: RESULT_SCHEMA })

if (!written) {
  return { lost: 'the author returned nothing' }
}

phase('Attack')
const attacks = await parallel([
  () => agent(`A text is about to be fixed by its digest: the first step of the second 3D test. You attack it before it is fixed. YOUR QUESTION: CAN IT BE RUN TO THE LETTER? You read it as the builder who has to carry it out and the operator who has to run it, with the code of 3D-1 open beside you.
${COMMON}
THE TEXT: ${S}/draft/text_of_step_0.md (its author's own notes: ${S}/draft/write.json; what the author told the coordinator: ${JSON.stringify(written.for_the_coordinator)}).
LOOK FOR: a sentence that cannot be carried out with the code and the files that exist (open the code: the maker's inputs and its refusals, where the harness takes its eyes from, how it sets thresholds, what its training loop keeps, what its tests hold); a step whose result would differ from run to run; a count whose definition is not the protocol's; a seed that the register does not give or that it lists as used; volumes that do not add up; a look that would change the training or cost far more than the text says; hours that the queue log of 3D-1 does not bear; a bound on disk or memory that the step would break; a gate that could pass while something is wrong; anything that needs a file from a closed folder; anything that would change a file of 3D-1. For each finding: the sentence of the text, what is wrong, how you know (file and line, or the command and its output), how grave it is (it would stop the step, it would give a wrong number without a word, it is unclear), and what the text should say instead.
YOUR OUTPUT: ${S}/attack_run/attack.json with {"written_utc", "verdict": one of "can be fixed as it is", "to be mended from the list", "to be written again", "findings": [...], "what_i_checked_and_found_right": [...], "not_checked": [...]}. Another reader attacks the same text with another question; do not open ${S}/attack_validity.`, { label: 'attack:run', phase: 'Attack', schema: RESULT_SCHEMA }),
  () => agent(`A text is about to be fixed by its digest: the first step of the second 3D test. You attack it before it is fixed. YOUR QUESTION: DOES IT LET ANYTHING IN THAT IT MUST NOT, AND IS EVERY NUMBER IN IT HONEST? You read it as a sceptical reviewer of the experiment that will follow it.
${COMMON}
THE TEXT: ${S}/draft/text_of_step_0.md (its author's own notes: ${S}/draft/write.json; what the author told the coordinator: ${JSON.stringify(written.for_the_coordinator)}).
LOOK FOR: anything that the step writes or prints that is, or lets a reader work out, a difference between two arms or between an arm and a rule, or the level of a rule on package eyes; any way in which what the step shows could later move a line, a margin, the number of steps or the choice of the score of the experiment that follows, and whether the text closes it (what is fixed before the step shows a level, and what is left open on purpose and said so); a seed of the test range that the step could touch; a number without a source, a judgement told as a measurement, a number of 3D-1 used as more than pilot information, a forecast; whether the rule that ends the plan can be met or missed by accident, whether its number for 'too few voxels' means anything, and whether one run of one seed can bear the rule for the longer form (how often would it call for the longer form by chance: work it out from the spreads that are open to you, and say what you assumed); whether development eyes that are looked at sixteen times can still serve the later experiment as development eyes, and what the text says about it; whether the answer to amendment A10 holds; whether the limits are told (one seed, one length, a side branch whose capillary beds no panel has judged, scratch code, an older copy of the instrument, assumed physics, a preset under a notice); whether a sentence says more than the step can show. For each finding: the sentence of the text, what is wrong, how you know, how grave it is (it would spoil the experiment that follows, it would mislead a reader, it is unclear), and what the text should say instead.
YOUR OUTPUT: ${S}/attack_validity/attack.json with {"written_utc", "verdict": one of "can be fixed as it is", "to be mended from the list", "to be written again", "findings": [...], "my_own_arithmetic": [...], "what_i_checked_and_found_right": [...], "not_checked": [...]}. Another reader attacks the same text with another question; do not open ${S}/attack_run.`, { label: 'attack:validity', phase: 'Attack', schema: RESULT_SCHEMA }),
])

const got = attacks.filter(Boolean)
if (got.length < 2) {
  log('an attack returned nothing: ' + got.length + ' of 2 lists exist; the mend says so and the coordinator decides whether the missing attack is run again')
}

phase('Mend')
const mended = await agent(`The text of the first step of the second 3D test was written by one author and attacked by ${got.length} reader${got.length === 1 ? ' (a second attack returned nothing: say so at the head of your result)' : 's, each apart'}. You did neither. You mend the text from the findings, and you are free to disagree with a finding if you can show why.
${COMMON}
THE DRAFT: ${S}/draft/text_of_step_0.md and ${S}/draft/write.json. THE ATTACKS: ${S}/attack_run/attack.json and ${S}/attack_validity/attack.json (what the attackers told the coordinator: ${JSON.stringify(got.map(g => ({ file: g.result_file, in_three_sentences: g.in_three_sentences, for_the_coordinator: g.for_the_coordinator })))}).
DO THIS. Open every finding and its evidence. For each: take it (and change the text), take it in another way (say how), or do not take it (say why, with your own evidence). Where two findings pull in opposite directions, decide and say so. Where a finding needs a decision that is the coordinator's or the owner's (a rule of the coordinator's list above is at stake, a line, a number that is pure judgement, hours beyond what the owner was told), do not decide it: write the text with the more careful reading and put the question to the coordinator. Do not weaken a rule of the coordinator's list. Do not add anything that no finding and no rule asks for.
YOUR OUTPUT: ${S}/text_of_step_0.md, the mended text, whole; ${S}/mend.json with {"written_utc", "text", "sha256_of_the_text", "words", "findings": [{"from", "finding", "taken": "yes" | "in another way" | "no", "what_changed_or_why_not"}], "questions_for_the_coordinator": [...], "what_a_builder_needs_first": [...], "not_known": [...]}. Write the digest of the text also to ${S}/text_of_step_0.sha256.candidate (the coordinator fixes the text; you do not).`, { label: 'mend', phase: 'Mend', schema: RESULT_SCHEMA })

if (!mended) {
  return { lost: 'the mend returned nothing', written, attacks: got }
}
return { written, attacks: got, mended }
}
