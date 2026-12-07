async function __wf(agent, parallel, pipeline, phase, log, args, budget, workflow) {
const meta = {
  name: 'three-d-2-step-0-text-settle',
  description: 'Settle the last thirty findings on the text of the first step of the second 3D test by named changes, as the coordinator\'s fourth rulings say, then hold mechanically that each is carried and nothing else changed, so that the coordinator can fix the text by its digest',
  phases: [
    { title: 'Settle', detail: 'one hand adds the named changes for the thirty findings of the two readers to those of final2 and makes the text again' },
    { title: 'Hold', detail: 'one reader holds, mechanically, that each finding has its change, nothing else changed, and every digest is that of its file' },
  ],
}

const N = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad'
const E = N + '/three_d/exp1'
const X = N + '/three_d/exp2_options'
const S = N + '/three_d/exp2/step0'
const F2 = S + '/final2'
const RULINGS_4 = S + '/RULINGS_OF_THE_COORDINATOR_1402.md'
const READ_SHA = 'f8149eca02701dcbaafec2dc03563894efdc62fe1984e68a094d38f5ac5b3316'

const COMMON = `
WHERE THIS STANDS. This project simulates the vessels of the human retina and an OCTA instrument that pictures them. Of a second 3D experiment only a FIRST STEP is taken for now; its TEXT is to be fixed by its digest before anything of it is built or run. The text was drafted, attacked, mended and brought to the coordinator's rulings three times. As the third rulings left it, it is ${F2}/text_of_step_0.md: 28,532 words, SHA-256 ${READ_SHA}, made by ${F2}/apply.py from a byte copy of the text before it (${F2}/text_as_the_two_checks_read_it.md) and 103 named changes in the files ${F2}/changes_*.txt (blocks "@@@ CHANGE label | kind | for | place | why", "@@@ OLD", "@@@ NEW", "@@@ END"; the kinds are finding, ruling, followed through, own reading; old words must stand exactly once when a change is applied); ${F2}/hold.py holds every digest that the text names against its file, and ${F2}/make_record.py writes the difference, the changed passages and the record (${F2}/apply.json). Read the docstrings of the three scripts first. Two readers then read what had changed: ${S}/final2_check_carried/check.json (four findings under new_findings, called "carried 1 to 4", and one entry under changes_for_nothing) and ${S}/final2_check_builder/check.json (26 findings, called "second builder 1 to 26"). Both said "words to settle: the coordinator can settle them", and every finding comes with words to put instead. The coordinator has ruled: ${RULINGS_4} (R34 to R38). Every finding is taken; the rulings say how two pairs of findings are joined and what holds between two earlier rulings.

THE RULES OF THE STEP THAT NO CHANGE MAY MOVE: only arm R is trained, in two runs of 8,000 and 16,000 steps with training seed 90, and three rehearsals of 200 steps with seed 91; no rule without learning is scored on a package eye; nothing printed or written is a difference between two arms or between an arm and a rule; no level of R's U or L on a development eye stands outside the sealed folder; no seed of 444001 to 444999 is touched; no seed, no list of eyes, no threshold, no number of a rule and no bound moves; the three fixed sentences of 8.2 stay word for word (ruling 37 adds a case to "not read" and changes none of the three).

CLOSED, DO NOT OPEN, LIST OR SEARCH INSIDE: ${N}/octa/round3, ${N}/octa/eval, ${N}/octa/data, ${N}/three_d/exp1_kept, ${N}/three_d/depth_forms; inside ${E}/harness the folders cache, cache_few, runs_trial, kept_for_the_record, every folder named answers_own or test_answers_own, and the file rules_trial.log; and the three files ${X}/package/contact_b.json, ${X}/package/contact_b.log and ${X}/package.json. A command that walks folders leaves these out by name.

RULES OF THIS RUN. You build no code of the step, grow no eye, make no volume, train nothing, score nothing; a small read-only command (a digest, a grep, a diff, arithmetic) is fine. Python is /opt/vev/bin/python; run it with -I -B. Every time that you write into a file is read from the clock by the command that writes it. If the tool that writes files refuses a file name, write the file with a small Python script and say so. Plain words and short sentences. No sentence of the text says how the work was organised.
`

const RESULT_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    sha256_of_the_text: { type: 'string' },
    in_three_sentences: { type: 'string' },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'sha256_of_the_text', 'in_three_sentences', 'for_the_coordinator', 'refused_by_a_safeguard'],
}

phase('Settle')
const settled = await agent(`You settle the last findings on the text of step 0 by named changes. You wrote none of the text and neither list.
${COMMON}
DO THIS, in ${F2} and nowhere else.
1. Take the digest of ${F2}/text_of_step_0.md: it must be ${READ_SHA}; if it is not, stop and say so. Keep the text and its record as they stand: copy text_of_step_0.md, apply.json, changes.json, difference.txt, changed_passages.md, filled_in.json and held.json into ${F2}/as_the_two_readers_read_it/ before you change anything.
2. Read ${RULINGS_4} whole, then both check files whole, then the passages of the text that each finding names (and the whole of sections 6.2, 6.4, 6.5, 7.4, 8.2, 9.1, 9.2, 10, 11 and 13, which most findings touch).
3. Add ONE new file of changes, ${F2}/changes_6_the_two_readers.txt, with a named change for every finding that changes the text: second builder 1 to 26 and carried 2, 3 and 4 (carried 1 changes no word: ruling 35; carried 3 is joined with second builder 17 and carried 4 with second builder 8: ruling 34), each with the words that its reader gives, fitted to the sentences as they stand. A reader's words are often given as running text: set them in the lines of the text, in its line length. Where a change makes another sentence untrue (a count of roles that may read a file, who starts what, how often a program is called, a row of 9.1, a point of 11.3, the table of 0.4, section 14), mend that sentence with a named change of the kind "followed through". The file sorts after the five that stand, so its changes are applied to the text as those left it: its old words are words of the text as it stands now.
4. The fourth rulings file is held by the text as the three before it are: its name and its SHA-256 (take it with sha256sum) in the head of the text, in 0.4 (with a row for each of R34 to R38 that says where it is carried) and in 2.5; hold.py must hold it. The folders and files that now lie in the step's folder beside the text (this rulings file, final2_check_carried/, final2_check_builder/, and what this run adds) are covered by the sentence of 9.1 on every file that is older than the digest file; see that the sentence still says so.
5. Ruling 38: look at the rows of 10.1, 10.2 and 10.4 once more for what these changes cost (a search by result_step0.py, a second reading of the memory, the output files of the tests): seconds. Change a row only if it moves; the head line of the hours (3.3 to 4.7 with priority, about 14 to 17 without) changes only if a row moves it. Say what you found.
6. Run apply.py (it must apply every change exactly once and fill the three clock values), then hold.py, then make_record.py, as their docstrings say; if make_record.py or hold.py must learn of the new changes file or the fourth rulings file, change them as little as that needs and say what you changed. apply.py --again must make the same bytes. Then write ${F2}/settled.json: {"written_utc", "sha256_of_the_text_i_started_from", "sha256_of_the_text", "words", "named_changes_before": 103, "named_changes_now", "findings": [{"reader": "carried" | "second builder", "finding", "changes": [labels], "taken": "with the reader's words" | "fitted" | "joined with another finding", "old_words", "new_words"}] (thirty entries; carried 1 with no change and the reason), "followed_through": [...], "rulings": [{"ruling", "where_carried"}] (R34 to R38), "hours_and_disk": {...}, "page_for_the_owner": <the page of ${F2}/apply.json, changed only if a number of it moved, at most 250 words>, "seeds_for_the_register": <the entries of ${F2}/apply.json, unchanged>, "difference_against_the_text_i_started_from": <the path of a unified diff that you write, ${F2}/difference_settled.txt, of the text as the two readers read it against the new text>, "questions_for_the_coordinator": [...]}.
7. CHANGE NOTHING ELSE: no rule, no number of a rule, no seed, no list, no threshold, no fixed sentence of 8.2 but the added case of "not read". Read your difference once before you return: every changed line is for a finding, a ruling or a sentence that a change made untrue.`, { label: 'settle', phase: 'Settle', schema: RESULT_SCHEMA })

if (!settled) {
  return { lost: 'the settle stage returned nothing' }
}

phase('Hold')
const held = await agent(`A text is about to be fixed by its digest: the first step of the second 3D test. One hand has just settled the last thirty findings of two readers by named changes (${F2}/changes_6_the_two_readers.txt; the record is ${F2}/settled.json; the text is ${F2}/text_of_step_0.md, which the settler reports as SHA-256 ${settled.sha256_of_the_text}; the text before these changes is ${F2}/as_the_two_readers_read_it/text_of_step_0.md, SHA-256 ${READ_SHA}). You wrote none of it. YOUR TASK IS MECHANICAL: you hold that what was ruled was done and nothing else. You do NOT read the text anew for further findings of substance: ruling 38 ends the reading. If you meet a sentence that the changes left untrue, or a change that is for nothing, list it with exact old and new words.
${COMMON}
DO THIS. You write under ${S}/final3_hold only (make it).
1. The digests: the text before (${READ_SHA}) and the text now; run ${F2}/apply.py --again (the same bytes) and ${F2}/hold.py (every digest that the text names is that of its file, the four rulings files among them: take those four again yourself with sha256sum and find each in the head of the text, in 0.4 and in 2.5).
2. Make the difference yourself (diff of the text before against the text now) and hold it against ${F2}/difference_settled.txt. Every changed line: is it for one of the thirty findings (the four of ${S}/final2_check_carried/check.json under new_findings; the 26 of ${S}/final2_check_builder/check.json), for a ruling of ${RULINGS_4}, or for a sentence that such a change made untrue? A changed line that is for none of these is listed.
3. Finding by finding, all thirty, with ${RULINGS_4} beside you: is it carried with its reader's words, or as rulings 34 to 37 join and decide? Carried 1 changes no word (ruling 35). Is any of them carried in one place and contradicted by an unchanged sentence in another? Search the text for the sentences that these changes can make untrue: "Every script" is started by the runner (second builder 13); which roles may read LOG.md (3); how often moves_step0.py and stops_step0.py are run (4, 5); "called three times" against a call that is made again (7); what result_step0.py reads (9); "from both scorers" (17); where the marks of the looks stand (19).
4. What no change may move (the list above): hold each against the changed lines. The three fixed sentences of 8.2 are word for word those of the text before; "not read" has one case more and no other word of section 8 changed. No seed, list of eyes, threshold, bound or number of a rule differs: compare sections 3.1, 3.2, 7.1 to 7.3 and 8.1 line by line with the text before and list every difference.
5. The numbers that the changes touch: the rows and the head line of the hours (10.1, 10.2) and the disk (10.4) add up as the text states them; the page for the owner in settled.json has at most 250 words and every number in it is the text's.
YOUR OUTPUT: ${S}/final3_hold/hold.json with {"written_utc", "sha256_of_the_text_before", "sha256_of_the_text_now", "verdict": "fix it" | "fix it after the changes I list" | "do not fix it", "findings_carried": [{"reader", "finding", "carried": "yes" | "in part" | "no", "where", "what_is_missing"}] (thirty), "rulings": [{"ruling", "holds": true | false, "what_is_wrong"}] (R34 to R38), "changed_lines_for_nothing": [...], "sentences_left_untrue": [{"where", "old_words", "new_words", "why"}], "what_did_not_move": [...], "numbers": [...], "not_checked": [...]}. Give exact old words and exact new words for everything that you list, so that the coordinator can settle it with a named change.`, { label: 'hold', phase: 'Hold', schema: RESULT_SCHEMA })

return { settled, held: held || { lost: 'the hold stage returned nothing' } }
}
