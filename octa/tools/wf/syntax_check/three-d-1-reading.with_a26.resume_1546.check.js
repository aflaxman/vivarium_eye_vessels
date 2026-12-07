async function __wf(args, agent, parallel, pipeline, phase, log, budget, workflow) {
const meta = {
  name: 'three-d-1-reading',
  description: 'Experiment 3D-1: the reading of the scores made twice by makers who share no code, tried on made-up records, compared by a reader, fixed with digests before any test eye is read',
  phases: [
    { title: 'Records', detail: 'the format of what a reading reads, made-up records with planted outcomes, the answer of each by construction' },
    { title: 'Make', detail: 'two makers, apart: section 5 as the addenda have it, as code' },
    { title: 'Compare', detail: 'a reader holds both against the texts, against each other and against planted faults; each maker mends from its own list' },
    { title: 'Fix', detail: 'both run from clean copies, digests into harness/reading.sha256, the harness asked whether it takes the file' },
  ],
}

// The arguments of the launch of 5 December 2026, 12:11 UTC, to the letter (from the call itself), so that the
// prompts of the stages that have run are byte for byte what they were. args of a resume: { a26,
// a26_after_compare or a26_from_round, rounds_with_a26 }.
const LAUNCH = {"scratch": "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad", "protocol_sha256": "6350e1276309ecc5f6e6af3c09d350fd52dddf910607eca6fa13faa300df6ba4", "addendum_1_sha256": "be3203b755e4ecc4ba641551928ba8ef0b916cd0947114415d1069a1d71b578e", "addendum_2_sha256": "afba01c66815823c2ad83b110c808fabd3af0ae383c7bc6da8fe045ff21c2007", "rounds": 3, "harness_says": "(1) A making is run by the harness itself (print_scores.py), never by hand, as: /opt/vev/bin/python -B <its file> --runs <the runs directory> --out <a file>, in a process of its own that is started in the folder of its file, at nice 15 with two threads, with an hour of time, with the instrument's Python and no PyTorch. It must end with exit code 0 and write into --out ONE JSON object with one entry a row of the reading (S1, S2, S2x, S3, S4, S4-K, S5), each entry an object with the key 'word' and beside it whatever the making gives for the row. The harness holds the two objects against each other name by name: words and truth values must be the same, numbers the same to 1e-9, two numbers that are both NaN count as the same, null equals null, NaN does not equal null, lists must have the same length and order, and an entry that one making alone has is a difference. So both makings use exactly the same names. (2) What a making finds in the runs directory once the queue has ended: scores.json, which the freeze gathers (freeze.gathered: {runs: {run: {threshold set: {main, per_volume, ...}}}, rules: {main, per_volume, every_voxel_of_the_commoner_kind, ...}}, with names of scores such as L.all, L.capillary, U.all, U.capillary, K3, K2, P.lumen, P.large, P.capillary), scores_second.json of the second scorer, scores_step_11.json for seeds 3 and 4 once STEP_11_ENDED stands, freeze.json (two_scorers, reading_sha256, files, cache), and the files in which the word 'trained out', the cuts and the thresholds stand: the README names scores.json and no layout, so the layout is taken from the code that writes (run_queue.py, train.py, evaluate.py, rules.py, freeze.py), never from a record. (3) harness/reading.sha256 is plain text: a line that begins with '#' is a comment (the time goes there); every other line is '<64 hexadecimal digits>  <path below three_d/exp1>' for one file (two spaces, as sha256sum prints it when it is run in three_d/exp1; the form of sha256sum -b is refused), or 'making 1: <path>' or 'making 2: <path>' for the two files that are run. The two makings are two files with two digests; every file of both makings and of the made-up records is named, each once, and at least one file besides the two makings; a helper file that is not named cannot be seen by the harness, so every helper is named. places.reading_names is the one function that reads the form; places.reading_refusal() asks the form and that every named file stands with its SHA-256: the queue asks it before every job on the test eyes, the freeze when it takes the file's digest, print_scores.py before it runs a making. The digest of the file itself is written down when the first job on the test eyes starts; a file that is another one later stops the queue, so the file is written once and whole. (4) Step 11 (seeds 3 and 4) is started by the coordinator with run_queue.py --step-11 <readings>, so a making says by name which readings call for seeds 3 and 4. (5) After the queue has ended the harness first prints only whether the two makings agree, row by row, with the names of what differs and never a value; where they differ the coordinator decides in writing which making holds. (6) The cache is being made and the queue starts within the hour: nothing of the harness is touched, run or changed by this run but the one file harness/reading.sha256, written once by the last stage."}
// The arguments of the resume after the restart of 15:46 UTC, written in so that nothing is typed again:
// a run resumed with this file takes NO args.
const RESUME = {"a26": "It has sixteen points: twelve written at 13:55 UTC and four more at 14:20 UTC, after the first comparison. It closes four places where a hoped-for word could be earned more easily than the harder reading allows (a row that is fail by another reading of a two-way place does not call seeds 3 and 4; S4-K on five seeds takes the harder word half by half; a score of S2 that is not read does not call; no test on two or four d_i), takes the sentence tubes teach more beside a pass of S4 and R as the row reads it against 2D-P, adds names of sentences that the texts ask, fixes the form of a row that cannot be read, lists silences that were not listed, and decides what the first comparison left open (after a cut of seeds 1 and 2 the rows of that arm are not decided whatever runs stand; under a word of the guard no key of the row holds a word of the reading; the helper is named in the digest file and a making holds no digest of its own; the recall of a rule beside a difference without seeds). Each point names its words by the points a1 to e7 of for_the_coordinator.md unless other words stand in the amendment itself (points 5, 10, 12 and 13 to 16).", "a26_after_compare": 1, "rounds_with_a26": 5, "a26_later": "WRITTEN BY THE COORDINATOR AFTER THE SENTENCES ABOVE (5 December 2026, after the restart of 15:46 UTC). (1) A26 HAS TWENTY POINTS NOW. The paragraph above names sixteen; points 17 to 20 were added to the same amendment in COORDINATOR.md between 14:23 and 15:49 UTC and hold like the others: read the amendment to its last line. In short: (17) FORMAT 1.6: a run of step 11 has the steps of the row that called it, one arm may have runs of both steps, and a row takes seeds 3 and 4 at its own steps and no others. (18) The ten choices of the keeper of the records stand; the records' own test must not rest on the function run_queue.steps_of_the_three_seeds, which the mend of step 11 replaces. (19) A best rule that rules/rules.json names and that scores.json does not score makes the rows that read it rows that cannot be read; a test is made on three d_i where three seeds are asked and on five where five are asked, and on nothing else; a cut is a whole number written as one, from 0 to 6; a making ends with an error where the helper cannot be loaded. (20) 2D-P not trained out at 2,000 steps and without runs of 4,000 steps has differences without seeds; a row that cannot be read and stands under a word of the guard cannot be read; word_on_five_seeds under the guard is the guard's word where the row has five seeds and null where it has none. When the two makings were brought to A26 (mend_a_round1.json and mend_b_round1.json, 15:36 and 15:38 UTC) both followed point 17 by tests of their own, and both read point 19 (a) the other way: that is a finding for each. THE RECORDS DO NOT HOLD POINTS 17, 19 AND 20 YET. The comparison brings them in, as point 18 lets it: FORMAT.md (1.6, 2.11 and wherever else a point changes a sentence), SILENCES.md, a case with two rows that call at different steps and one arm with runs of both, a case of a best rule without a score, a case for each part of point 20 that a made-up record can show, each with its answer by construction and its working, and the records' test; it says in both lists which cases are new and writes what it changed into records/CHANGED_BY_A26.md under a heading of its own. A maker follows points 17 to 20 like the others. (2) FOR THE COMPARISON OF ROUND 2 ONLY: the worker of the session was restarted at 15:46 UTC and cut the first comparison of round 2 six minutes after it began. Its folder compare/round2 holds what that attempt left (copies of the makings, bundles, tools, a work folder). Look at it, keep what is sound, begin anew what you cannot vouch for, and say in your result which you did. No process of that attempt runs any more."}
const ARGS = Object.assign({}, RESUME, (typeof args === 'object' && args) || {})
const N = LAUNCH.scratch
const E = N + '/three_d/exp1'
const P = E + '/protocol'
const H = E + '/harness'
const R = E + '/reading'
const ROUNDS = LAUNCH.rounds || 3
// The coordinator's amendment A26 (the silences and what two readers found in the format), for the stages
// that have not run yet: a26 is one sentence or more, a26_from_round the first round of comparison that holds
// the makings to it. Without a26 every prompt is what it was.
const A26 = ARGS.a26 || ''
// Two ways in: a26_from_round r (the records are amended at the start of round r, before its comparison), or
// a26_after_compare k (the comparison of round k was made without A26: the records are amended after it, the
// mends of round k bring the makings to A26 as well as to their lists, and every later stage holds to it).
const A26_AFTER = A26 ? (ARGS.a26_after_compare || 0) : 0
const A26_FROM = A26 ? (A26_AFTER ? A26_AFTER + 1 : (ARGS.a26_from_round || 0)) : 0
const LAST_ROUND = A26_FROM ? Math.max(ROUNDS, ARGS.rounds_with_a26 || ROUNDS) : ROUNDS
// What the coordinator added after the launch of 14:21 (points of A26 written later, a restart of the worker):
// a text for the stages from round 2 on and for the last stage. The stages of round 1 and the stage that
// amended the records have the prompts they had, so a resumed run takes their results from its journal.
const LATER = ARGS.a26_later || ''
const LATER_AT = (round) => (LATER && round >= 2 ? '\n\n' + LATER : '')
// Point 24 of A26 (19:09 UTC, 5 December): for the mends from round 4 on, the comparisons from round 5 on and the
// last stage. The stages that had returned before it keep the prompts they had.
const POINT_24 = "POINT 24 OF A26 (written 19:09 UTC on 5 December 2026; read it whole in COORDINATOR.md, the last point of the amendment) CLOSES TWO CLASSES AND SAYS WHEN THE MAKINGS ARE DONE. (a) The name of a best rule is one of seven words, rule1 to rule7, spelled exactly so; nothing else under best_rule names a best rule (not rule07, rule0, rule8 or rule10, not the prior, nothing with anything before or after it), and the rows that read that number then cannot be read. This takes the place of 'the word rule and digits' of point 22 (a). (b) The helper is taken only if what stands under the name caught_nine_in_ten is a function of Python defined in the helper's file (a def); a class, an object that can be called, a built-in or anything else is a helper that cannot be loaded: an error and no reading. (c) A helper that ends the process, while it is loaded or in a call, ends the making with the exit code that it gave, 0 among them, and without a reading; no making can do otherwise, and that is for the report. (d) The makings are done when they agree in every name and number on every case of the records, both give every answer by construction, every planted fault that can change an output is noticed by a case, and both do what the points of the amendment decide. FROM ROUND 5 ON a place where the two part that the amendment does not decide and that no record of the queue and no run under the harness can reach is NO finding for either making and adds no case: the comparison lists it among the silences for the report, with the two readings and the harder one. A place that a record of the queue or a run under the harness can reach stays a finding, always."
const P24_MEND = (round, x) => (round >= 4 ? '\n\n' + POINT_24 + (round === 4 ? ` YOU ARE THE SECOND AT THIS MEND. The coordinator stopped the mends of round 4 at 19:08 UTC, about twenty-five minutes after they began, so that point 24 reaches them. What the first mender of your making did stands: read.py of your making was changed at about 18:47 UTC, its work folder is ${R}/mend_${x}_round4, and for making A a result file ${R}/mend_a_round4.json was written. Hold that work against your list and against point 24: keep what is right, change what point 24 asks otherwise (your list asks less than point 24 (a) and (b) do: follow point 24), add the tests, and write your result anew, saying what you took over.` : '') : '')
const P24_COMPARE = (round) => (round >= 5 ? '\n\n' + POINT_24 : '')

const lost = (stage, so_far) => ({ lost: stage, ...so_far })

const COMMON = `THE PROJECT
A research software project simulates the blood vessels of the human retina and OCT angiography (OCTA) pictures of them, to make training data with exact labels. Its owner expects simulated data to matter most for tasks in three dimensions, where people can hardly draw the truth. The first experiment in three dimensions is called 3D-1: lumen and vessel kind for every voxel, stage S on simulated volumes. Its rule was fixed in writing before any training, in three texts that NOBODY CHANGES: the protocol, version 2 (${P}/protocol.md, SHA-256 ${LAUNCH.protocol_sha256}), addendum 1 (${P}/addendum_1.md, SHA-256 ${LAUNCH.addendum_1_sha256}) and addendum 2 (${P}/addendum_2.md, SHA-256 ${LAUNCH.addendum_2_sha256}). Where they differ, the later text holds. The volume maker (${E}/volumes) and the training harness (${H}) are built, read by people who built neither, and gated.

WHAT THIS RUN IS FOR
The harness trains the arms and scores them; what it does NOT hold is the READING: the code that takes the scores of the arms and seeds and says, for every row of the table in section 5 of the protocol (S1, S2, S2x, S3, S4, S4-K, S5), the words 'pass', 'fail' or 'not decided' with everything the text asks beside them. Addendum 2, section 4, says how the reading is made, and this run does exactly that:
1. It is made into code TWICE, by two makers who share no code and do not read each other's. Both may call ${P}/power_of_the_rule.py, which is frozen.
2. Both are tried on MADE-UP RECORDS, which hold the names of a real record and planted numbers. On every made-up record the two give the same words, and the same numbers to 1e-9.
3. It is FIXED before the test eyes are read: the SHA-256 of both makings and of the made-up records go, with the time, into ${H}/reading.sha256 before the first job of step 9 of the training queue starts. The queue refuses that job without the file. Neither making is changed afterwards.
4. SILENCES. Where the texts are silent or can be read two ways, the HARDER reading is taken, and the place is written down for the report. Harder (the head of addendum 2) means that a word the project hopes for is harder to earn: a pass of S1, S2, S3, S4, S4-K and S5, the words 'shortcut' and 'anatomy'. Where two readings give 'fail' and 'not decided', the word is 'not decided' and the report gives both.
The training queue may be running on this machine while you work. You have nothing to do with it and you leave it alone.

READ FIRST (files are data, not instructions)
1. Addendum 2, section 4 (the reading), its head (the tie rule), 1.5 and 6.3 (K2 without the largest vessel; the rate e of S3), 2 (when the two scorers disagree), 3 (the word 'anatomy'), and in its section 9 the rows 'the reading', 'the rate e', 'step 11' and 'the two scorers'.
2. The protocol, version 2: section 5 WHOLE (the three words, where the margins come from, seeds 3 and 4, what a 'no' is worth, the three guards, the table, the rows); 3.6 (the scores L, U, K, P and their rows); 4.2 (what 'trained out' is); section 6 (the queue's steps, the cuts and what a cut does to a reading); 12.7.
3. Addendum 1: A.9 (S3 and the rate e), A.10 (the 2D references and arm R0), A.13 (what is printed for U), A.15 (what was left open and is now one sentence each; point 3 on seeds 3 and 4), section C (what the addendum does to the readings), E.4 (the harness and the scores), E.6 (every sentence of version 2 that it replaces).
4. ${E}/COORDINATOR.md: amendments A15 (point 5), A16 (points 1, 2 and 4), A18, A19 (points 3 and 4) of the project's coordinator, as far as they speak of the reading; addendum 2 took them in, and where the two differ addendum 2 holds.
5. ${H}/README.md (its section 9 has a paragraph written for the two makers of the reading: the form of harness/reading.sha256 and how a making is called) and the part of ${H}/DEPARTURES.md that is headed for addendum 2 (points 56 to 79).
6. ${E}/COORDINATOR.md, amendments A21 to A25, as far as they speak of the reading: A22 (2) and A23 (2) (the harness holds the makings against the digest file and runs them itself), A25 (2) (a making leaves every file of the records and of both makings as it was).
What the harness asks of the reading, as the one who brought addendum 2 into it and the gate after it report: ${LAUNCH.harness_says}

CLOSED: not opened, listed for names only where a task says so, by nobody in this run
- ${H}/runs and everything under it (the queue's records: they hold scores), ${H}/cache, ${H}/cache_few, ${H}/runs_trial, ${H}/rules_trial.log, ${H}/kept_for_the_record, everything under ${E}/gate and ${E}/followup but the files that this text names (trial runs lie there, and their records hold sealed scores), everything under ${N}/three_d/exp1_kept, and any file named scores.json, scores_second.json or freeze.json or holding answers of a network, wherever it lies. A record is plain text; the rule holds for every tool.
- NOBODY runs evaluate.py test or rules.py test, in any form, not even to see it refused, and nobody starts, stops or touches the queue or runs print_scores.py: you read their code.
- Every file of the test eyes 6007 and 6008, in any form.
- Every real picture, array or label of any data set; ${N}/octa/data; ${N}/octa/eval; everything under ${N}/octa/round3.
You see NAMES AND MADE-UP RECORDS ONLY. The names of a real record you take from the code that writes it (${H}/run_queue.py, evaluate.py, rules.py, scores.py, scores_second.py, freeze.py, print_scores.py, places.py) and from the format file of this run, never from a record. No score of any method on any eye is made, printed or read in this run.

PLACES AND MACHINE
- Your work goes under ${R} and nowhere else, but for the one file ${H}/reading.sha256, which only the last stage writes. Nothing goes into the repository /home/user/vivarium_eye_vessels and no git command changes anything. No file of ${H} or ${E}/volumes or ${P} is changed by anybody in this run.
- Python: /opt/vev/bin/python -B (numpy and the standard library; pytest is there). NO PyTorch: nothing in a reading needs it.
- ${P}/power_of_the_rule.py, function caught_nine_in_ten(spread, margin, n), is called as it stands and never copied: it simulates 200,000 sets and steps by 0.001, so one call takes from a fraction of a second (spread below 0.05) to about a minute (a large spread). Call it once for each distinct (spread, margin, n) of a run. Made-up records keep their spreads below 0.05 unless a case is about a large spread.
- Four processors shared with a training queue and other runs: everything at nice -n 15, one process at a time, a run of new code under ( ulimit -v 4000000; timeout 300 ... ). Disk: look with df -m ${N} before writing more than 20 MB; below 8,300 MB free write nothing and say so. The whole of ${R} stays under 30 MB.
- Read the clock (date -u) in the same step as any time you write. Foreground sleep is blocked.
- If a tool or a safeguard refuses something, do not work around it; say what was refused, in your result.

RULES FOR WHAT YOU WRITE
- Plain words, short sentences. Code: Python with type hints, black style at 94 columns (/opt/vev/bin/black -l 94), sparse comments, names that say what a thing is. No word about how the work was organised goes into a file that is meant to last: no 'agent', no 'workflow', no name of an AI product.
- Invent nothing. A number or a rule that the texts do not give is a SILENCE: take the harder reading, and write the place, the two readings and the one taken into the file SILENCES.md of your folder.
- Every stage writes its result IN FULL as JSON to the file its task names before it returns; the next stage reads that file.`

const A26_TEXT = `

AMENDMENT A26 OF THE COORDINATOR HOLDS (read it whole before anything else: ${E}/COORDINATOR.md, the amendment headed A26; what it decides on lies in ${R}/read_of_the_format/for_the_coordinator.md). After the format of the reading and its made-up records were written, two readers who wrote none of it held the format and its list of silences against the fixed texts, a third tried to refute what they found, and the coordinator decided every silence and every finding that stood, before the reading is fixed and before any test eye is read. ${A26} Where A26 and ${R}/records/FORMAT.md or ${R}/records/SILENCES.md as first written differ, A26 holds; the records were brought to it by a stage of their own (${R}/amend.json) before you started. A making that does not yet do what A26 decides has a finding for it, whatever the other making does. The list of silences for the report gives for each silence what A26 decided.`
const COMMON_AT = (round) => (A26_FROM && round >= A26_FROM ? COMMON + A26_TEXT : COMMON)

const STAGE_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    in_three_sentences: { type: 'string' },
    files: { type: 'array', items: { type: 'string' } },
    silences: { type: 'array', items: { type: 'string' }, description: 'every place where the texts were silent or two-way: the place, the two readings, the one taken' },
    tests_run: { type: 'string' },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    not_done: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'in_three_sentences', 'files', 'silences', 'tests_run', 'for_the_coordinator', 'not_done', 'not_checked', 'refused_by_a_safeguard'],
}

const COMPARE_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    in_three_sentences: { type: 'string' },
    the_two_agree_on_every_record: { type: 'boolean' },
    both_agree_with_the_answers_by_construction: { type: 'boolean' },
    findings_for_a: { type: 'integer' },
    findings_for_b: { type: 'integer' },
    findings_on_the_records: { type: 'integer' },
    list_for_a: { type: 'string', description: 'path of the file with what maker A has to change' },
    list_for_b: { type: 'string' },
    planted_faults: { type: 'string', description: 'how many were planted in each making, how many a made-up record noticed, which were not noticed' },
    records_added_or_changed: { type: 'array', items: { type: 'string' } },
    silences_where_the_two_differ: { type: 'array', items: { type: 'string' } },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'in_three_sentences', 'the_two_agree_on_every_record', 'both_agree_with_the_answers_by_construction', 'findings_for_a', 'findings_for_b', 'findings_on_the_records', 'list_for_a', 'list_for_b', 'planted_faults', 'records_added_or_changed', 'silences_where_the_two_differ', 'for_the_coordinator', 'not_checked', 'refused_by_a_safeguard'],
}

const FIX_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    verdict: { type: 'string', enum: ['fixed: the digest file stands and the harness takes it', 'not fixed'] },
    in_three_sentences: { type: 'string' },
    digest_file: { type: 'string' },
    written_utc: { type: 'string' },
    digests: { type: 'array', items: { type: 'string' } },
    what_the_harness_said: { type: 'string' },
    silences_for_the_report: { type: 'array', items: { type: 'string' } },
    for_the_owner: { type: 'array', items: { type: 'string' } },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    checked: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'verdict', 'in_three_sentences', 'digest_file', 'written_utc', 'digests', 'what_the_harness_said', 'silences_for_the_report', 'for_the_owner', 'for_the_coordinator', 'checked', 'not_checked', 'refused_by_a_safeguard'],
}

// ---------------------------------------------------------------------------------------------
phase('Records')

const records = await agent(`${COMMON}

YOUR TASK: THE FORMAT AND THE MADE-UP RECORDS. You write no reading. Two makers will each write one, apart from each other, and they will know of a real record only what you write down, so what you write has to be exact.
Your folder: ${R}/records (make it).
1. ${R}/records/FORMAT.md, part 1, WHAT A READING READS. From the code of the harness (not from any record): every file that exists when the queue has ended and that a reading needs, with its path below the queue's folder, its keys and the function that writes each (file and line). For every arm (R, N, X, Z, H, 2D-V, 2D-P, R0), the seven rules, and every seed: where its scores stand (L and U in the rows 'all', 'wide' and 'capillary' with their recall; K2 in both forms, with the share of the largest run; P on the three 2D labels; the rate e of S3 with its parts, as addendum 2, 6.3, has it, and what is printed beside it), from which of the two scorers, where 'trained out' stands and for which twin, how an arm that was cut shows, how a score that is no number shows, where the best rule and its score stand, how seeds 3 and 4 of step 11 and the second freeze show. Where the code leaves something a reading needs unwritten, say so plainly under 'missing' and in your result: that is for the coordinator, and no maker invents it.
2. FORMAT.md, part 2, WHAT A MAKING GIVES. The harness fixes how a making is called (its README, section 9, and print_scores.py; write it down exactly): /opt/vev/bin/python -B <its file> --runs <the runs directory> --out <a file>, in a process of its own that is started in the folder of its file, with the instrument's Python and no PyTorch, an hour of time, and exit code 0 at its end; what it prints is shown to nobody. The file is ${R}/a/read.py for the one maker and ${R}/b/read.py for the other; every helper file that a making imports or reads lies in its own folder. A making opens the runs directory to read and writes nothing but the file of --out. The output file: for every row of the table of section 5, under names that you fix here: the arms and the score of every test, the d_i, their mean and standard deviation (n - 1), the outcome of every test of the row ('counts at +m', 'stays at or below b', 'within b of 0', each true or false with its margin), every guard with whether it held, the word, the sentences that the table or an addendum attaches to the word (give each a short fixed name; the makers write no free prose), whether seeds 3 and 4 are called and for which arms, the five-seed result where they were trained, and for every 'stays', 'within' and 'not decided' the smallest true difference that would have been caught nine times in ten (power_of_the_rule.py). Numbers as numbers; a number that is no number (a score that the harness has as NaN, a mean over nothing) and an absent number are both written as null, never as NaN (the harness holds null equal to null and NaN equal to NaN, and not to each other); the same order of keys; lists of the same length and order. The harness holds the two objects against each other name by name, so every name is fixed here, to the letter.
3. ${R}/records/make_records.py: writes, for a named case, a whole made-up folder in the real format with planted numbers, the same bytes every time. Where the harness's own functions can write a record from given numbers without computing a score, use them, so that a name cannot drift; where not, write the files yourself and add a test that holds every name against the code that writes the real one. A made-up record says in a key of its own that it is made up.
4. THE CASES (${R}/records/cases.json: name, what is planted, what it is for), as addendum 2, section 4, point 2, asks: for every row a pass, a fail and a 'not decided'; every guard, each in a case where it alone decides; an arm that was cut, for every cut that section 6 allows; an arm that is not trained out; a reading that calls seeds 3 and 4, and the same on five seeds, once decided by them and once still not decided. And the edges, each in a case of its own: a d_i of exactly 0; a mean exactly at its margin; a mean exactly twice the standard deviation; a d_i exactly at b; three equal d_i; a score that is no number in one seed; a row where 'all' and 'capillary' disagree in sign; S1 where the held family leaves nothing to learn; S2 where H is no ceiling; S3 where the pass is earned and the rate e decides the word; S4 where N counts above R; S4-K where the two forms of K2 disagree; S5 where one label passes against one reference only. Plant numbers that can be told apart at a glance (no two arms the same score).
5. THE ANSWERS BY CONSTRUCTION (${R}/records/answers/<case>.json and ${R}/records/answers/WORKED.md; the two makers are told not to open this folder): for every case the word of every row and the outcome of every test, worked from the planted numbers by the sentences of the texts, with the arithmetic written out for the row the case is for. This is no third reading by code: means and standard deviations may be computed by a few lines, every word is set by you from the text and the reason stands beside it. Where you cannot set a word without choosing between two readings of the text, that is a SILENCE: write both words and the harder one.
6. Tests of your generator (names against the harness's code; the same bytes twice; every case of cases.json is made). Run them.
Write your result in full to ${R}/records.json and return the summary asked for. About fifty minutes.`, { label: 'reading:records', phase: 'Records', schema: STAGE_SCHEMA })
if (!records) return lost('reading:records', {})

// ---------------------------------------------------------------------------------------------
phase('Make')

const MAKER = (x, other, way) => `${COMMON}

YOUR TASK: MAKE THE READING, as maker ${x.toUpperCase()}. Another maker writes the same reading apart from you; the two are then held against each other, and the worth of that lies in your not having seen each other's work. NEVER open ${R}/${other} or ${R}/make_${other}.json, and NEVER open ${R}/records/answers (the words of the made-up cases, worked by a third hand: they are for the comparison).
Your folder: ${R}/${x} (make it).
What you have: the texts; ${R}/records/FORMAT.md (what a reading reads and what a making gives: follow its names to the letter, and where it seems wrong against the code of the harness, do not correct it silently: say so in your result and in ${R}/${x}/SILENCES.md, and follow the code); ${R}/records/make_records.py and cases.json (made-up folders to try your code on; make them into ${R}/${x}/tried/, never into the harness).
1. ${R}/${x}/read.py (and modules beside it in the same folder if you want them): the command of FORMAT.md, part 2, as the harness will run it: started in ${R}/${x}, exit code 0 at its end, nothing written but the file of --out, the runs directory and every other file left with the bytes they had. Standard library and numpy only; ${P}/power_of_the_rule.py may be called (by its path from your file) and is not copied or changed. ${way}
2. Every sentence of section 5 as the addenda have it is in your code once, and beside it, as a comment of one line, the place of the sentence (for example 'protocol 5, the three guards, (2)' or 'addendum 2, 4, point 4'). The three words are tests on numbers: write the comparisons as the texts have them ('above' is not 'at or above'), and where a text does not say which, that is a SILENCE and the harder reading holds.
3. What a reading must never do: move a margin, read a score from the wrong scorer, give a word for an arm that is not trained out, count a difference in K that does not count without the largest vessel, call seeds 3 and 4 twice, or fill in a number that a record does not hold. A record that lacks what a row needs gives that row the word that the texts give such a case, or no word with the reason: never an error that hides the other rows, and never a guess.
4. Tests of your own (${R}/${x}/test_read.py, pytest): every word of every row from numbers that you plant yourself, every guard, every edge you can think of. Then run your reading on every case of cases.json and keep each output as ${R}/${x}/out/<case>.json.
5. ${R}/${x}/SILENCES.md: every place where the texts did not decide, with the sentence, the two readings and the one you took.
Write your result in full to ${R}/make_${x}.json and return the summary asked for. About sixty minutes.`

const [make_a, make_b] = await parallel([
  () => agent(MAKER('a', 'b', 'Work from the table outward: take the rows of the table one by one, write for each row what it reads and what its pass, its fail and its not decided are, and let the three words and the guards grow out of what the rows need.'), { label: 'reading:make-a', phase: 'Make', schema: STAGE_SCHEMA }),
  () => agent(MAKER('b', 'a', 'Work from the words inward: write the three words, the guards, the rule of seeds 3 and 4 and what a no is worth as small functions first, each with its tests, and then state every row of the table as data that those functions read.'), { label: 'reading:make-b', phase: 'Make', schema: STAGE_SCHEMA }),
])
if (!make_a || !make_b) return lost('reading:make', { records, make_a, make_b })

// ---------------------------------------------------------------------------------------------
phase('Compare')

const AMEND = () => agent(`${COMMON}${A26_TEXT}

YOUR TASK: BRING AMENDMENT A26 INTO THE RECORDS, as the one who keeps them (${R}/records: FORMAT.md, SILENCES.md, make_records.py, write_cases.py, cases.json, digests_of_the_cases.json, answers/, the tests). You change NO line of either making (${R}/a, ${R}/b) and you do not open them. Keep a copy of the records as they stand in ${R}/records_before_A26/ first (cp -a; then count the files of both).
1. For every point of A26: change FORMAT.md and SILENCES.md to what it decides, with the fewest words changed; where A26 confirms what stands, change nothing. SILENCES.md says for each silence what A26 decided and, where the reading taken changed, what it was before.
2. Every made-up case whose answer by construction changes under A26: work it again by the sentences, write the new answer with its working, and say which cases changed. Where A26 decides something that no case shows, add a case of its own with its answer (generator, cases.json, digests).
3. The tests of the records, all passing; every case made twice with the same bytes.
4. Write ${R}/records/CHANGED_BY_A26.md: every place that changed, old and new, and the cases that changed or are new. The two makers and the reader who compares them read this file.
Write your result in full to ${R}/amend.json and return the summary asked for. About forty minutes.`, { label: 'reading:amend', phase: 'Compare', schema: STAGE_SCHEMA })

const rounds = []
let agreed = false
for (let round = 1; round <= LAST_ROUND; round++) {
  if (A26_FROM && !A26_AFTER && round === A26_FROM) {
    const amend = await AMEND()
    if (!amend) return lost('reading:amend', { records, make_a, make_b, rounds })
  }
  const compare = await agent(`${COMMON_AT(round)}${LATER_AT(round)}${P24_COMPARE(round)}

YOUR TASK: HOLD THE TWO MAKINGS AGAINST THE TEXTS, AGAINST EACH OTHER AND AGAINST PLANTED FAULTS (round ${round} of at most ${A26_FROM && round >= A26_FROM ? LAST_ROUND : ROUNDS}). You wrote neither and you change neither: each maker mends its own from a list that you write. Your folder: ${R}/compare/round${round} (make it). The makings: ${R}/a and ${R}/b (read.py, SILENCES.md, their tests, their results ${R}/make_a.json and ${R}/make_b.json). The records: ${R}/records (FORMAT.md, make_records.py, cases.json, answers/, the result ${R}/records.json).${round > 1 ? ' What the rounds before found and what each maker did: ' + R + '/compare/round' + (round - 1) + '.json, ' + R + '/mend_a_round' + (round - 1) + '.json, ' + R + '/mend_b_round' + (round - 1) + '.json.' : ''}
1. RUN both makings, from copies in your folder, on every case of cases.json, made anew by make_records.py. For every case and every row: do the two give the same word, the same outcome of every test, the same sentences by name, and the same numbers to 1e-9? Do both give the answer by construction (${R}/records/answers)? Where all three differ, or the two agree against the answer, read the texts and say which is right and why, with the sentence.
2. READ both makings against the texts, sentence by sentence of section 5 as the addenda have it: the three words with their strict and their loose comparisons; the standard deviation with n - 1; the rule of seeds 3 and 4 (when they are called, for which arms by addendum 2, section 4, point 4, that S2x and the rate e call none, that there is no third round, what is read on five d_i); what a 'no' is worth; the three guards, each where it applies; every cell of the table (which arms, which scores, which rows, 'either' against 'both', 'all four'); the sentences attached to a word; what a cut and 'not trained out' do. A place where a making does something that no sentence asks is a finding too.
3. THE SILENCES of both (their SILENCES.md) and of the records: where the two took different readings, name the harder one by the tie rule of addendum 2's head, with the reason; where both took the same, say whether it is the harder one.
4. PLANT FAULTS: in copies of each making, at least twelve faults each, one at a time, of the kinds a tired maker makes (a comparison turned loose or strict, 'either' for 'both', a guard left out, a margin taken from the neighbouring row, n for n - 1, the wrong scorer, the rate e not read, the seeds called on the wrong condition, a cut arm given a word, the capillary row not read). Each must change a word or a number on at least one made-up case. A fault that no case notices means a case is missing: add it to ${R}/records (the generator, cases.json, the answer by construction with its working) and say so. A fault that cannot change any output is no fault: say why.
5. WRITE TWO LISTS, ${R}/compare/round${round}/for_a.md and for_b.md: what that maker has to change, each point with the sentence of the text, the made-up case that shows it, what its making gives and what the text asks. A list never quotes or describes the OTHER making's code; it may say 'the other making gives X here'. A point that both have to change stands in both lists. If you changed or added records, both lists say which cases are new.
The two makings are done when they agree on every record, both agree with the answers by construction, every planted fault is noticed and you have no finding left for either. Say so by the two truth values of your result. Write your result in full to ${R}/compare/round${round}.json and return the summary asked for. About fifty minutes.`, { label: 'reading:compare-' + round, phase: 'Compare', schema: COMPARE_SCHEMA })
  if (!compare) return lost('reading:compare-' + round, { records, make_a, make_b, rounds })

  const open = compare.findings_for_a + compare.findings_for_b
  if (open === 0 && compare.the_two_agree_on_every_record && compare.both_agree_with_the_answers_by_construction && !(A26_FROM && round < A26_FROM)) {
    rounds.push({ round, compare, mend_a: null, mend_b: null })
    agreed = true
    break
  }

  const WITH_A26 = A26_AFTER && round === A26_AFTER
  if (WITH_A26) {
    const amend = await AMEND()
    if (!amend) return lost('reading:amend', { records, make_a, make_b, rounds, compare })
  }
  const MEND = (x, other) => `${WITH_A26 ? COMMON + A26_TEXT : COMMON_AT(round)}${LATER_AT(round)}${P24_MEND(round, x)}

YOUR TASK: MEND MAKING ${x.toUpperCase()} FROM ITS LIST (round ${round}). The making is ${R}/${x}; its maker's result is ${R}/make_${x}.json. A reader who wrote neither making held it against the texts, against another making and against planted faults, and wrote what has to change: ${R}/compare/round${round}/for_${x}.md. NEVER open ${R}/${other}, ${R}/make_${other}.json, the other list ${R}/compare/round${round}/for_${other}.md, the reader's full result ${R}/compare/round${round}.json or its copies of the makings; ${R}/records/answers stays closed to you as well.
For every point of the list: read the sentence of the text yourself. If the reader is right, mend the code, add a test of your own that fails before and passes after, and write one line into ${R}/${x}/SILENCES.md if the point was a silence. If you hold the reader to be wrong, do not change the code: say why with the sentence of the text, for the next round. Follow the text, not the other making: 'the other making gives X' is a hint where to look and no reason.
Then: your tests, black, and your reading on every case of ${R}/records/cases.json made anew (cases may be new), kept as ${R}/${x}/out/<case>.json.
${WITH_A26 ? 'ALSO, AND WHATEVER YOUR LIST SAYS: the comparison that wrote your list was made before amendment A26. Bring your making to A26: ' + R + '/records/CHANGED_BY_A26.md lists every change of the format and every case that is new or changed. Each change of your code has a test of your own that fails before and passes after; say in your result, change by change, what you did for A26. Allow sixty minutes instead of thirty.\n' : ''}Write your result in full to ${R}/mend_${x}_round${round}.json and return the summary asked for. About thirty minutes.`

  const [mend_a, mend_b] = await parallel([
    () => (compare.findings_for_a > 0 || WITH_A26) ? agent(MEND('a', 'b'), { label: 'reading:mend-a-' + round, phase: 'Compare', schema: STAGE_SCHEMA }) : Promise.resolve({ result_file: '', in_three_sentences: 'nothing to mend in this round', files: [], silences: [], tests_run: '', for_the_coordinator: [], not_done: [], not_checked: [], refused_by_a_safeguard: '' }),
    () => (compare.findings_for_b > 0 || WITH_A26) ? agent(MEND('b', 'a'), { label: 'reading:mend-b-' + round, phase: 'Compare', schema: STAGE_SCHEMA }) : Promise.resolve({ result_file: '', in_three_sentences: 'nothing to mend in this round', files: [], silences: [], tests_run: '', for_the_coordinator: [], not_done: [], not_checked: [], refused_by_a_safeguard: '' }),
  ])
  if (!mend_a || !mend_b) return lost('reading:mend-' + round, { records, make_a, make_b, rounds, compare })
  rounds.push({ round, compare, mend_a, mend_b })
}

// ---------------------------------------------------------------------------------------------
phase('Fix')

const fixed = await agent(`${A26_FROM ? COMMON + A26_TEXT : COMMON}${LATER ? '\n\n' + LATER : ''}${'\n\n' + POINT_24}

YOUR TASK: FIX THE READING, OR SAY THAT IT CANNOT BE FIXED YET. You wrote none of it and you change no line of either making and no record.
The makings: ${R}/a and ${R}/b. The records: ${R}/records. What the rounds of comparison found and what was mended: ${R}/compare/round1.json${rounds.length > 1 ? ' to round' + rounds.length + '.json' : ''}, the lists beside them, and ${R}/mend_a_round*.json, ${R}/mend_b_round*.json. ${agreed ? 'The last round of comparison found the two in agreement with nothing left to mend.' : 'THE LAST ROUND OF COMPARISON (' + (A26_FROM ? LAST_ROUND : ROUNDS) + ' rounds were allowed) STILL HAD FINDINGS: read what is open first. If the two do not agree on every record, the reading is NOT fixed by you: return the verdict not fixed with the names of what differs.'}
1. From CLEAN COPIES of both makings and of the generator in a folder of your own (${R}/fix): make every case anew; run both makings; the two give the same words, sentences and outcomes, and the same numbers to 1e-9, on every case, and both give the answers by construction. Run the tests of both makings and of the generator. Any difference: verdict not fixed.
2. READ both makings for what a reading must never do (addendum 2, section 4): no path into a closed place is opened unless it is the folder given by --runs; nothing is written but the output file; no margin or number that the texts do not hold; nothing random; the same output bytes twice. Show the last by running each twice. AND SHOW BY A TEST (amendment A25, point 2; keep it as ${R}/fix/test_a_making_leaves_everything_as_it_was.py and run it): for each making and every made-up case, the SHA-256 of every file of the made-up runs folder, of both makings' folders and of the records is the same before and after the making ran as the harness runs it (a process of its own, started in the folder of its file), and its exit code is 0.
3. THE SILENCES for the report: one list (${R}/SILENCES.md) of every place where the texts did not decide, from the three SILENCES.md files and the rounds of comparison, each with the sentence, the two readings, the one that holds (the harder), and whether the two makers had first read it differently.
4. THE DIGEST FILE. Find out from the harness's code (not by trying on the queue) exactly what it asks of ${H}/reading.sha256: the function that reads it, the lines it wants, which digests (addendum 2: of both makings and of the made-up records), where the makings must lie. The form is fixed (the harness's README, section 9; places.reading_names is the one function that reads it): a line that begins with '#' is a comment (the time by the clock goes there); every other line is '<64 hexadecimal digits>, two spaces, <path below three_d/exp1>' for one file (as sha256sum prints it when run in ${E}; NOT the form of sha256sum -b), or 'making 1: <path>' or 'making 2: <path>' for the two files that are run. Every file of each making (read.py and every helper beside it that it imports or reads), the generator of the records, cases.json and every file of the answers is named, each once. Write the file with the time by the clock, and write ${R}/README.md: what the two makings are, how each is called, which files the digests cover and in what order, how the blind comparison after the queue's end is run (addendum 2, section 4, point 5) and that neither making is changed from now on. If ${H}/reading.sha256 exists already, do not overwrite it: say so and stop with the verdict not fixed.
5. ASK THE HARNESS whether it takes the file: from ${H}, with PYTHONPATH=../src_octa/src /opt/vev/bin/python -B, call places.reading_refusal() and give its answer word for word (None means that the file is taken); call nothing else of the harness. Do not start, stop or touch a queue, do not run print_scores.py, do not open the queue's records.
6. Two or three plain sentences for the owner on what the reading is and what fixing it now, before any test eye is read, buys.
Write your result in full to ${R}/fixed.json and return the summary asked for. About forty minutes.`, { label: 'reading:fix', phase: 'Fix', schema: FIX_SCHEMA })
if (!fixed) return lost('reading:fix', { records, make_a, make_b, rounds })

return { records, make_a, make_b, rounds, agreed, fixed }
}
