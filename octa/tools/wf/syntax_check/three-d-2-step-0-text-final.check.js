async function __wf(agent, parallel, pipeline, phase, log, args, budget, workflow) {
const meta = {
  name: 'three-d-2-step-0-text-final',
  description: 'Bring the mended text of the first step of the second 3D test to the coordinator\'s rulings (the second set among them), then have two readers who wrote none of it check it before it is fixed by its digest',
  phases: [
    { title: 'Apply', detail: 'one hand holds the mended text against the rulings R1 to R21, changes what does not yet say them, and counts its hours again' },
    { title: 'Check', detail: 'two readers apart: ruling by ruling and finding by finding; and the text against itself, as a builder' },
  ],
}

const N = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad'
const E = N + '/three_d/exp1'
const X = N + '/three_d/exp2_options'
const S = N + '/three_d/exp2/step0'
const SEEDS = N + '/three_d/seeds'
const RULINGS = S + '/RULINGS_OF_THE_COORDINATOR_0959.md'
const RULINGS_2 = S + '/RULINGS_OF_THE_COORDINATOR_1045.md'

const COMMON = `
WHERE THIS STANDS. This project simulates the vessels of the human retina and an OCTA instrument that pictures them. A first 3D experiment, 3D-1, ended on 6 December 2026 and decided nothing. Of a second experiment only a FIRST STEP is taken for now (a count on eyes that the package grows, the checks of the volume maker, and trainings of one arm on eyes that never test); it fixes no protocol and reads no test eye. The TEXT of that step is to be fixed by its digest before anything of it is built or run. It was written by one author (${S}/draft/text_of_step_0.md, with draft/write.json), attacked by two readers apart (${S}/attack_run/attack.json: can it be run to the letter; ${S}/attack_validity/attack.json: does it let anything in that it must not), and mended by a third hand (${S}/text_of_step_0.md, with ${S}/mend.json: finding by finding what was taken, and questions for the coordinator). The coordinator ruled twice: ${RULINGS} (R1 to R15, written while the mend ran; the mender found the file and wrote the text again to carry them, and says in the text's 0.4 where each is carried) and ${RULINGS_2} (R16 to R21, written after the mend: they answer the twenty points that the mend put to the coordinator, and the mended text does not carry them yet). Both files are the coordinator's. The rulings are decided; where one changes a rule of the first brief (rule 1: one training; rule 2: the level of R may be printed), the ruling holds. The mended text has 22,743 words and the digest ab8e839b7c8809c6e13bc06890e8f2c99d0c184244f2bc1d6b66723133bde1dc.

THE FIRST BRIEF'S RULES, AS THEY STAND AFTER THE RULINGS: only arm R is trained, in two runs of 8,000 and 16,000 steps with training seed 90, and three rehearsals of 200 steps with seed 91 (R6); no rule without learning is scored on a package eye, no second arm is trained, nothing printed or written is a difference between two arms or between an arm and a rule, and no level of R's U or L on a development eye stands outside the sealed folder (R1; spreads between eyes and between scans are shown at the two ends, R17); no test eye exists and no seed of 444001 to 444999 is touched; eyes from commit 8afc4d2 of the package (worktree ${N}/wt/eyes_8afc4d2, read only, never moved), 3 mm at the fovea, volumes by the unchanged maker of 3D-1 on its frozen copy of the instrument, truth by the scratch truth of 3D-1, preset angiovue_3mm under its notice; seeds from the register (${SEEDS}/seeds_register.md): training eyes 558001 up, threshold and development eyes 385001 up without 385035 and 385090, scan seeds 100 e + q; the default lines (0.05 and 0.02) are quoted and nothing is read against them; the trainings run at nice 5 with two threads ahead of other work, all else at nice 15; nothing under ${E} is changed; what ends or stops the step is fixed with numbers; every time in a file comes from the clock; no sentence says how the work was organised.

WHAT 3D-1 MAY BE USED FOR. Its scores are pilot information from an experiment that decided nothing: a spread, a time, a count, a size without its sign. No sentence tells a difference between two arms of 3D-1, or between an arm and a rule, as a finding, a trend or a hint.

CLOSED, DO NOT OPEN, LIST OR SEARCH INSIDE: ${N}/octa/round3, ${N}/octa/eval, ${N}/octa/data, ${N}/three_d/exp1_kept, ${N}/three_d/depth_forms; inside ${E}/harness the folders cache, cache_few, runs_trial, kept_for_the_record, every folder named answers_own or test_answers_own, and the file rules_trial.log; and, by ruling R3, the three files ${X}/package/contact_b.json, ${X}/package/contact_b.log and ${X}/package.json. A command that walks folders (find, grep -r, ls -R) leaves these out by name. In ${E}/harness/runs you may read trained_out.json, queue.log and the log.jsonl of a run; nothing else there.

RULES OF THIS RUN. You change no file outside the folder your task names. You build no code of the step, grow no eye, draw no number of a scan of the step, make no volume, train nothing, score nothing; a small read-only command (a digest, a grep, a line count, arithmetic) is fine. Python is /opt/vev/bin/python; run it with -I -B. If the tool that writes files refuses a file name, write the file with a small Python script and say so; never leave a result out silently. Plain words and short sentences.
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

phase('Apply')
const applied = await agent(`You bring the mended text of step 0 to the coordinator's rulings. You wrote none of it.
${COMMON}
DO THIS.
1. Read both rulings files whole, then the mended text whole, then mend.json (what the mender took, what it left, its twenty points for the coordinator) and, where a ruling answers a finding, that finding in the attack that made it.
2. For each ruling R1 to R21: find every place of the text that it touches (a ruling often touches several sections: what is trained, what a look writes, the rule of section 8, the hours, the gate, the list of files, the limits). Change those places so that the text says what the ruling says, to the letter of the ruling, and no more. The mender already carried R1 to R15: hold each against the text all the same, leave what is right and say so, and change only what does not say the ruling. R16 to R21 are new to the text: R16 (the second count in two ways, twelve networks), R17 (spreads shown, means sealed), R18 (the search in the closed folders was run; the gate writes the sentence), R19 (two written lines of the coordinator, not five), R20 (the mender's readings confirmed: say them as decided, no longer as readings that wait for a word) and R21. The text holds both rulings files by their digests as they stand now (take them again with sha256sum), and its section on what waits for the coordinator lists only what still waits. Where the mender took 'the more careful reading' of a question that a ruling now decides otherwise, the ruling holds.
3. What follows from the rulings and has to be worked out again, with the arithmetic shown in your result: the machine hours part by part with the second run of 8,000 steps (times from 3D-1's queue log: ${E}/harness/runs/queue.log and ${X}/memo/cost.json), what they become without priority, the disk that the step keeps with the sealed folder, the count of trainings, looks and scored volumes, and the seeds that the text takes (list them as the register will hold them: number, kind, what is done on it).
4. Change nothing else. Do not shorten or reword what no ruling touches. Keep the numbering of the sections. The mended text is put together by ${S}/mend/assemble.py from pieces; you may work on a copy of that way in your own folder or on the text itself, but your text must not depend on files outside ${S}/final. The text must stay one that a builder can carry out and a reader can check.
5. Then read your text once from its first line as a builder who has only it, and mend what the rulings left crooked (a sentence that still speaks of one run, a file list without the sealed folder, a look that would print a level).
YOUR OUTPUT, in a folder of your own ${S}/final (make it): ${S}/final/text_of_step_0.md, the whole text; ${S}/final/apply.json with {"written_utc", "sha256_of_the_text", "words", "rulings": [{"ruling", "places_changed": [...], "already_done_by_the_mender": true | false, "how_it_reads_now"}], "worked_out_again": {...}, "seeds_for_the_register": [...], "left_as_the_mender_had_it": [...], "questions_for_the_coordinator": [...]}. Also give, in apply.json under "page_for_the_owner", a text of at most 250 words in plain words for an owner who was not there: what the step does, what it shows and what it seals, what can stop it, what it costs in machine hours with and without priority, and what it cannot show.`, { label: 'apply', phase: 'Apply', schema: RESULT_SCHEMA })

if (!applied) {
  return { lost: 'the apply stage returned nothing' }
}

phase('Check')
const checks = await parallel([
  () => agent(`A text is about to be fixed by its digest: the first step of the second 3D test, brought to the coordinator's rulings by one hand (${S}/final/text_of_step_0.md, with ${S}/final/apply.json). You wrote none of it. YOUR QUESTION: DOES IT SAY WHAT WAS DECIDED, AND IS EVERY FINDING ANSWERED?
${COMMON}
DO THIS.
1. Ruling by ruling, R1 to R21 (both files: ${RULINGS} and ${RULINGS_2}): read the ruling, then find in the final text every place that it touches. Does the text say what the ruling says, everywhere, and nothing that contradicts it anywhere? Look hardest at R1 (search the whole text for any file, print or log that would hold a level of U or L of R on a development eye outside the sealed folder: the list of what a look writes, the rehearsal, the thresholds, the second scorer, the gate, the result), at R5 (no place where a failed check still 'ends the plan'), at R6 and R7 (no place that still reads the look at 8,000 steps inside the long run as the rule's input; the three fixed sentences word for word) and at R4 (no C4 on a development eye, by a test).
2. Finding by finding, the 14 of the validity attack (V1 to V14) and the 15 of the attack on the run: is it closed in the final text, or left with a reason that holds (mend.json and apply.json say which)? A finding that neither a mend nor a ruling answers is a finding of yours.
3. The numbers: every digest that the text states, taken again; the seeds against the register (none in an entry; none of 444001 to 444999; none of 385035 and 385090); the scans, volumes, trainings and looks added up; the hours added up from the queue log's times; the disk.
4. The text against the brief's rules as they stand after the rulings, one by one.
5. Anything that a sentence says more than the step can show; anything that tells a difference of 3D-1 as a finding or a hint; any word on how the work was organised.
YOUR OUTPUT: ${S}/final_check_rulings/check.json with {"written_utc", "sha256_of_the_text_i_read", "verdict": "can be fixed as it is" | "to be mended from the list", "rulings": [{"ruling", "holds": true | false, "where", "what_is_wrong"}] (twenty-one of them), "findings_of_the_attacks": [{"finding", "closed": "yes" | "left with a reason that holds" | "open", "where"}], "numbers": [...], "new_findings": [{"sentence", "what_is_wrong", "how_grave", "words_to_put_instead"}], "not_checked": [...]}. Another reader checks the same text with another question; do not open ${S}/final_check_builder.`, { label: 'check:rulings', phase: 'Check', schema: RESULT_SCHEMA }),
  () => agent(`A text is about to be fixed by its digest: the first step of the second 3D test (${S}/final/text_of_step_0.md). You wrote none of it and you read it WITHOUT its history: do not open the draft, the attacks, the mend or the rulings (they are in ${S}/draft, attack_run, attack_validity, mend.json, the two files RULINGS_OF_THE_COORDINATOR_*.md and final/apply.json: leave them closed). YOUR QUESTION: CAN A BUILDER WHO HAS ONLY THIS TEXT AND THE CODE OF 3D-1 CARRY IT OUT, AND DOES THE TEXT AGREE WITH ITSELF?
${COMMON}
DO THIS.
1. Read the text from its first line to its last as the builder and then as the operator. Write down, in order, every step you would take: what you copy from where, what you change in a copy, what you run with which seeds, what each program writes and where, what the gate checks, when a training starts, what a look does, what the result holds. Where you would have to guess, that is a finding; where two sentences ask for things that cannot both be done, that is a finding; where a step would differ from run to run, that is a finding.
2. With the code of 3D-1 open (${E}/truth, ${E}/volumes, ${E}/harness/*.py and their tests; read, change nothing, run nothing in place): does what the text asks of each file exist under the names it uses? Can the looks be made as it says without changing the training? Can the sealed folder be kept sealed by the programs it names (who writes it, who reads it, what a crash leaves)? Can the gate's every check be written as a command?
3. The text against itself: every number that stands twice is the same both times (seeds, counts of eyes, scans, volumes, looks, hours, megabytes, digests); every file named in one section is in the list of files; every rule that stops the step has a place where it is checked and a file where its outcome is written; the fixed sentences of the result cover every outcome.
4. Time and room: the hours from the times it cites; the memory of a training that holds the volumes it names (the text may say that it was never measured; then the gate must measure it before the long run); the disk against its bound.
YOUR OUTPUT: ${S}/final_check_builder/check.json with {"written_utc", "sha256_of_the_text_i_read", "verdict": "can be fixed as it is" | "to be mended from the list", "the_steps_i_would_take": [...], "findings": [{"sentence", "what_is_wrong", "how_i_know", "how_grave": "would stop the step" | "would give a wrong number without a word" | "a builder has to guess", "words_to_put_instead"}], "found_right": [...], "not_checked": [...]}. Another reader checks the same text with another question; do not open ${S}/final_check_rulings.`, { label: 'check:builder', phase: 'Check', schema: RESULT_SCHEMA }),
])

const got = checks.filter(Boolean)
if (got.length < 2) {
  log('a check returned nothing: ' + got.length + ' of 2 exist; the coordinator decides whether the missing check is run again')
}
return { applied, checks: got }
}
