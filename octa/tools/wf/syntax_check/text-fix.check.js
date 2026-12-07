async function __wf(agent, parallel, pipeline, phase, log, args, budget, workflow) {
const meta = {
  name: 'three-d-2-step-0-text-fix',
  description: 'Mend the text of the first step of the second 3D test from the lists of its two checks, by the coordinator\'s third rulings, then have two readers who wrote none of it read only what changed before the text is fixed by its digest',
  phases: [
    { title: 'Mend', detail: 'one hand carries the 30 findings of the two checks into the text by named changes, by rulings R22 to R33, and counts hours and disk again' },
    { title: 'Read', detail: 'two readers apart: every finding carried and nothing else changed; and the changed passages as a builder would carry them out' },
  ],
}

const N = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad'
const E = N + '/three_d/exp1'
const X = N + '/three_d/exp2_options'
const S = N + '/three_d/exp2/step0'
const SEEDS = N + '/three_d/seeds'
const RULINGS_1 = S + '/RULINGS_OF_THE_COORDINATOR_0959.md'
const RULINGS_2 = S + '/RULINGS_OF_THE_COORDINATOR_1045.md'
const RULINGS_3 = S + '/RULINGS_OF_THE_COORDINATOR_1207.md'
const READ_TEXT = S + '/final/text_of_step_0.md'
const READ_SHA = 'ab5621cad6a14e7f58e21568000c1698e18df04a16a990601843b566d59efa38'
const OUT = S + '/final2'

const COMMON = `
WHERE THIS STANDS. This project simulates the vessels of the human retina and an OCTA instrument that pictures them. A first 3D experiment, 3D-1, ended on 6 December 2026 and decided nothing. Of a second experiment only a FIRST STEP is taken for now (a count on eyes that the package grows, the checks of the volume maker, and trainings of one arm on eyes that never test); it fixes no protocol and reads no test eye. The TEXT of that step is to be fixed by its digest before anything of it is built or run. It was drafted, attacked by two readers, mended, and brought to the coordinator's rulings R1 to R21 (${RULINGS_1}, ${RULINGS_2}): that text is ${READ_TEXT}, 24,580 words, SHA-256 ${READ_SHA}. Two readers who wrote none of it then checked it apart: ${S}/final_check_rulings/check.json (its seven findings stand under the key new_findings; they are called "rulings-check 1 to 7") and ${S}/final_check_builder/check.json (23 findings under the key findings; "builder 1 to 23"). Both said "to be mended from the list"; every finding is small and comes with words to put instead. The coordinator then ruled a third time: ${RULINGS_3} (R22 to R33). In short: every finding is taken with its check's words unless a ruling says otherwise; the rulings decide the few places where a check left a choice; hours and disk are worked out again; nothing else of the numbers moves.

THE RULES OF THE STEP THAT NO MEND MAY MOVE: only arm R is trained, in two runs of 8,000 and 16,000 steps with training seed 90, and three rehearsals of 200 steps with seed 91; no rule without learning is scored on a package eye, no second arm is trained, nothing printed or written is a difference between two arms or between an arm and a rule, and no level of R's U or L on a development eye stands outside the sealed folder (spreads between eyes and between scans are shown at the two ends); no test eye exists and no seed of 444001 to 444999 is touched; eyes from commit 8afc4d2 of the package (worktree ${N}/wt/eyes_8afc4d2, read only, never moved), 3 mm at the fovea, volumes by the unchanged maker of 3D-1 on its frozen copy of the instrument, truth by the scratch truth of 3D-1, preset angiovue_3mm under its notice; seeds as the text lists them (training eyes 558001 up, threshold and development eyes 385001 up without 385035 and 385090, scan seeds 100 e + q); the default lines (0.05 and 0.02) are quoted and nothing is read against them; nothing under ${E} is changed; every time in a file comes from the clock; no sentence says how the work was organised.

WHAT 3D-1 MAY BE USED FOR. Its scores are pilot information from an experiment that decided nothing: a spread, a time, a count, a size without its sign. No sentence tells a difference between two arms of 3D-1, or between an arm and a rule, as a finding, a trend or a hint.

CLOSED, DO NOT OPEN, LIST OR SEARCH INSIDE: ${N}/octa/round3, ${N}/octa/eval, ${N}/octa/data, ${N}/three_d/exp1_kept, ${N}/three_d/depth_forms; inside ${E}/harness the folders cache, cache_few, runs_trial, kept_for_the_record, every folder named answers_own or test_answers_own, and the file rules_trial.log; and the three files ${X}/package/contact_b.json, ${X}/package/contact_b.log and ${X}/package.json. A command that walks folders (find, grep -r, ls -R) leaves these out by name. In ${E}/harness/runs you may read trained_out.json, queue.log and the log.jsonl of a run; nothing else there.

RULES OF THIS RUN. You change no file outside the folder your task names. You build no code of the step, grow no eye, draw no number of a scan of the step, make no volume, train nothing, score nothing; a small read-only command (a digest, a grep, a line count, a diff, arithmetic) is fine. Python is /opt/vev/bin/python; run it with -I -B. Every time that you write into a file is read from the clock by the command that writes it. If the tool that writes files refuses a file name, write the file with a small Python script and say so; never leave a result out silently. Plain words and short sentences.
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

phase('Mend')
const mended = await agent(`You mend the text of step 0 from the lists of its two checks, by the coordinator's third rulings. You wrote none of the text and neither list.
${COMMON}
DO THIS.
1. Read ${RULINGS_3} whole, then both check files whole (in the builder's file also the_steps_i_would_take and not_checked; in the other also verdict_in_words and not_checked), then the text whole. Take the digest of the text first: it must be ${READ_SHA}; if it is not, stop and say so.
2. Work on a byte copy of the text in a folder of your own, ${OUT} (make it). Make every change as a NAMED CHANGE: a file of changes (old words, new words, the finding or ruling it is for) and a small script that applies them to the byte copy and fails loudly where old words are not found exactly once, so that the text can be made again from the copy and the changes. ${S}/final/apply.py and its edits files show one way; your script must not depend on files outside ${OUT} but for reading ${READ_TEXT}.
3. Carry all 30 findings, each with the words that its check gives to put instead, as the rulings R22 to R33 say. Where two findings speak of one sentence, one wording carries both. Where a ruling decides a choice that a check left open, the ruling holds (R23 the seal and the mark with the kept weights; R24 the second scorer with --cells at every call; R25 the gate called three times and what is held after its third call; R26 files and fixed words for what the gate reads; R27 the closed places by path, with your list of every file under three_d/exp1 that the step opens to read; R28 the sixth role and which Python runs what; R29 memory; R30 the small things; R31 the clause in the fixed sentence of 5.2 and in 3.3). Where the words of a check do not fit the sentences around them, fit them and say so.
4. Then follow each change through the whole text. Taking a finding often makes another sentence untrue: a count of roles (five becomes six), of calls of the gate (twice becomes three times, in 11.2, 11.3, 10.3, section 9 and wherever "the second call" is said), of scripts and tests in 11.1, of rows in 9.1, of points in section 14, the table of 2.3, the table of 0.4 (which now also says where each of R22 to R33 is carried), and the head of the text, 0.4 and 2.5, which hold the rulings files by digest: there are three now (take all three again with sha256sum). Search the text for every such sentence and mend it; each is a named change with its reason. Section 14 lists only what still waits for the coordinator.
5. Work out again, row by row with the arithmetic in your record: the machine hours of 10.1 with the 19 calls of second_step0.py with --cells (each call builds the four scenes of the development eyes; take the seconds of a first scan of a field from where 10.1 has them) and with whatever else of the rulings costs time; what the hours become without priority (10.2); the disk of 10.4 with opened/<name>.out, harness/READING.md, started.json and the scratch place; and R30's free disk in the unit of the floor, read by a command with the clock. If the head line of the hours changes (the text says 3.3 to 4.5 machine hours with priority and about 13 to 17 without), every place that says it changes with it.
6. CHANGE NOTHING ELSE. No rule, no number of a rule, no seed, no list of eyes, no threshold; nothing in sections 7.1 to 7.3 and 8 but the two forms that R30 names. Do not shorten or reword what no finding and no ruling touches. Keep the numbering of the sections.
7. Read your text once from its first line as a builder who has only it, and mend what your own changes left crooked; such a mend is a named change too.
8. Write the difference for the readers: ${OUT}/difference.txt, a unified diff of ${READ_TEXT} against your text with three lines of context, and ${OUT}/changed_passages.md: for every named change its number, the section, the old words, the new words, and what it is for.
YOUR OUTPUT: ${OUT}/text_of_step_0.md, the whole text; ${OUT}/apply.json with {"written_utc", "sha256_of_the_text_i_started_from", "sha256_of_the_text", "words", "named_changes": <count>, "lines_untouched": <count of the lines of the old text that stand unchanged>, "findings": [{"check": "rulings-check" | "builder", "finding": <number>, "changes": [<numbers of the named changes>], "taken": "with the check's words" | "fitted" | "as the ruling decides", "how_it_reads_now"}] (thirty of them), "rulings": [{"ruling", "where_carried"}] (R22 to R33), "followed_through": [{"sentence_that_became_untrue", "where", "change"}], "files_under_exp1_that_the_step_opens_to_read": [...], "worked_out_again": {"hours": {...}, "without_priority": {...}, "disk": {...}}, "page_for_the_owner": <at most 250 words in plain words for an owner who was not there: what the step does, what it shows and what it seals, what can stop it, what it costs in machine hours with and without priority, and what it cannot show; start from the page in ${S}/final/apply.json and change only what the mend changed>, "seeds_for_the_register": <the six entries of ${S}/final/apply.json, unchanged unless a change touched them; say which>, "questions_for_the_coordinator": [...], "to_fix_the_text": <what the coordinator does to fix it, step by step>}.`, { label: 'mend', phase: 'Mend', schema: RESULT_SCHEMA })

if (!mended) {
  return { lost: 'the mend stage returned nothing' }
}

phase('Read')
const reads = await parallel([
  () => agent(`A text is about to be fixed by its digest: the first step of the second 3D test. Two checks listed 30 small findings; one hand has mended the text from the lists by the coordinator's third rulings (${OUT}/text_of_step_0.md, with ${OUT}/apply.json, ${OUT}/difference.txt and ${OUT}/changed_passages.md). You wrote none of it. YOUR QUESTION: IS EVERY FINDING CARRIED AS RULED, AND DID NOTHING ELSE CHANGE?
${COMMON}
DO THIS.
1. Make the difference yourself (diff of ${READ_TEXT}, whose digest must be ${READ_SHA}, against ${OUT}/text_of_step_0.md) and hold it against ${OUT}/difference.txt. Count the changed lines.
2. Finding by finding, all 30 (the seven under new_findings of ${S}/final_check_rulings/check.json; the 23 under findings of ${S}/final_check_builder/check.json), with ${RULINGS_3} beside you: is it carried in the new text, with its check's words or as the ruling decides, in every place that it touches? A finding that is carried in one place and contradicted in another is open.
3. Ruling by ruling, R22 to R33: does the text say what the ruling says, and nothing that contradicts it? Look hardest at R25 (search the whole text for "twice", "second call", "both calls", "two calls": no place may still read as if the gate were called twice), at R28 (no place that still counts five roles), at R24 (no place where a scorer writes more into sealed/ than the list, or where a move is formed from the second scorer) and at R23 (the result may not say that nobody opened the sealed scores).
4. Every changed line of the difference: is it for a finding, a ruling, or a sentence that a finding made untrue (apply.json, followed_through)? A change that is for none of them is a finding of yours. And the rules that no mend may move (the list above): hold each against the changed lines; sections 7.1 to 7.3 and 8 may differ only in the two forms that R30 names.
5. The numbers: every SHA-256 that the text states, taken again with sha256sum (the three rulings files among them); the hours of 10.1 and 10.2 added up from their rows, and every place that states the head line of the hours; the disk of 10.4 added up; the counts of calls of the gate, roles, scripts, looks (19) and trainings (two and three) wherever they stand; the seeds against ${SEEDS}/register.json (none in an entry of the register; none of 444001 to 444999; none of 385035 and 385090).
6. The page for the owner in apply.json: at most 250 words, and every number in it is the text's.
YOUR OUTPUT: ${S}/final2_check_carried/check.json with {"written_utc", "sha256_of_the_text_i_read", "verdict": "can be fixed as it is" | "words to settle: the coordinator can settle them" | "to be mended again", "findings_carried": [{"check", "finding", "carried": "yes" | "in part" | "no", "where", "what_is_missing"}] (thirty), "rulings": [{"ruling", "holds": true | false, "where", "what_is_wrong"}] (twelve), "changes_for_nothing": [...], "numbers": [...], "new_findings": [{"sentence", "where", "what_is_wrong", "how_grave", "words_to_put_instead"}], "not_checked": [...]}. For every new finding give the exact old words and the exact new words, so that the coordinator can settle it by a named change. Another reader reads the same text with another question; do not open ${S}/final2_check_builder.`, { label: 'read:carried', phase: 'Read', schema: RESULT_SCHEMA }),
  () => agent(`A text is about to be fixed by its digest: the first step of the second 3D test (${OUT}/text_of_step_0.md). It was checked whole once by a reader in your place; since then one hand has changed it in about a hundred places (${OUT}/difference.txt shows every changed line against the text that was checked; ${OUT}/changed_passages.md lists the changes). You wrote none of it and you read it WITHOUT its history: do not open the drafts, the attacks, the mends, the rulings or the earlier checks (they lie in ${S}/draft, attack_run, attack_validity, mend, mend.json, final, final_check_rulings, final_check_builder, the files RULINGS_OF_THE_COORDINATOR_*.md and COORDINATOR_ON_THE_APPLY_STAGE_1134.md, and ${OUT}/apply.json: leave them closed). YOUR QUESTION: CAN A BUILDER WHO HAS ONLY THIS TEXT AND THE CODE OF 3D-1 CARRY OUT EVERY CHANGED PASSAGE, AND DOES EACH AGREE WITH THE TEXT AROUND IT?
${COMMON}
DO THIS.
1. Read the whole text once, so that you know the step. Then go through the changed passages one by one, each with the unchanged text around it and with every other place of the text that speaks of the same thing.
2. For each changed passage, as the builder and then as the operator: can it be done to the letter? Is every file that it names in the list of files (9.1), every script in the list of what is built (11.1), every role in the table of roles (2.3), every stop in the list of stops (7.4), every check of the gate in 11.2 with a file to read and a file to write? Does it contradict a sentence that did not change (a count, an order, who may open what, when the gate is called, what a look writes)? Would two builders build the same thing from it?
3. With the code of 3D-1 open (${E}/truth, ${E}/volumes, ${E}/harness/*.py and their tests; read, change nothing, run nothing in place): where a changed passage names a function, a file, an option or a line of that code (scores.py, scores_second.py with its options --truth, --answers, --out, --cells, --volumes, evaluate.py, train.py, places.py, data.py, run_queue.py, checks.py), does it exist under that name and do what the passage says?
4. The order of 11.3 against the three calls of the gate, the coordinator's two lines, the rehearsal and the two runs: write down the order in which an operator would do them, and say where the text would let two operators differ. The same for what happens after a stop of 7.4 and after a look that was cut.
5. Time and room of the changed passages: the calls of the second scorer and their seconds, the memory that the gate now writes, the disk of the new files.
YOUR OUTPUT: ${S}/final2_check_builder/check.json with {"written_utc", "sha256_of_the_text_i_read", "verdict": "can be fixed as it is" | "words to settle: the coordinator can settle them" | "to be mended again", "the_order_i_would_follow": [...], "passages": [{"change": <its number in changed_passages.md>, "can_be_done_to_the_letter": true | false, "agrees_with_the_text_around_it": true | false, "what_is_wrong"}], "findings": [{"sentence", "where", "what_is_wrong", "how_i_know", "how_grave": "would stop the step" | "would give a wrong number without a word" | "a builder has to guess" | "a word", "words_to_put_instead"}], "found_right": [...], "not_checked": [...]}. For every finding give the exact old words and the exact new words, so that the coordinator can settle it by a named change. Another reader reads the same text with another question; do not open ${S}/final2_check_carried.`, { label: 'read:builder', phase: 'Read', schema: RESULT_SCHEMA }),
])

const got = reads.filter(Boolean)
if (got.length < 2) {
  log('a reader returned nothing: ' + got.length + ' of 2 exist; the coordinator decides whether the missing reading is made again')
}
return { mended, reads: got }
}
