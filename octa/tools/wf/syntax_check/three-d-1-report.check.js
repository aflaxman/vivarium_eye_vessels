async function __wf(agent, parallel, pipeline, phase, log, budget, workflow) {
const meta = {
  name: 'three-d-1-report',
  description: 'Experiment 3D-1, stage S: after the queue has ended and the scores were printed by the fixed reading, the report is written from the frozen files, its numbers computed again by a third hand, attacked by two readers, mended and checked',
  phases: [
    { title: 'Obligations', detail: 'every sentence of the fixed texts that says what the report must state, as a numbered list' },
    { title: 'Numbers', detail: 'the tables from the frozen files; a third hand computes the deciding numbers again' },
    { title: 'Write', detail: 'the report and a short summary for the owner' },
    { title: 'Attack', detail: 'two readers apart: every claim against numbers and texts; what is missing' },
    { title: 'Fix', detail: 'the writer mends from both lists; a checker traces numbers and gives the verdict' },
  ],
}

// Constants in the place of args, written by the coordinator after the queue had ended (6 December 2026), so that a
// resume needs no args: Workflow({scriptPath: <this file>, resumeFromRunId: <run>}).
const N = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad'
const E = N + '/three_d/exp1'
const A = {
  protocol_sha256: '6350e1276309ecc5f6e6af3c09d350fd52dddf910607eca6fa13faa300df6ba4',
  addendum_1_sha256: 'be3203b755e4ecc4ba641551928ba8ef0b916cd0947114415d1069a1d71b578e',
  addendum_2_sha256: 'afba01c66815823c2ad83b110c808fabd3af0ae383c7bc6da8fe045ff21c2007',
  printed: `the file ${E}/report_printed_0248.txt (95 lines, exit code 0, nothing on the error stream; the command ran once, from 02:48:06 to 02:51:05 UTC on 6 December 2026): first the blind comparison, 'agree' for each of S1, S2, S2x, S3, S4, S4-K and S5; then the scores of every run and of every rule for the nine names that it shows; then the words of the reading, which for every row are 'not decided: not trained out'`,
  holds: 1,
  step_11: `no row calls seeds 3 and 4 (seeds_3_and_4.called is false in every row of both makings), so step 11 was not started: ${E}/harness/runs/step_11.json and scores_step_11.json do not exist, and the mend of step 11 that amendment A27 fixed by digest was not put in place`,
  coordinator_says: `The queue ended at 02:41:15 UTC on 6 December 2026 with every job done (50 trainings, the 2 jobs of the word 'trained out', 42 threshold jobs, 43 jobs on the test eyes, the second scorer on the threshold fields and on the test eyes, the comparisons, the freeze) and with no cut in force; the test eyes were read from 02:09:14 UTC on, by the queue's step alone. The freeze (${E}/harness/runs/freeze.json, written 02:41:14 UTC) names 1,798 files with their SHA-256. Held by the coordinator between 02:51 and 02:53 UTC, after print_scores.py had ended: 1,796 of them have the digest of the freeze, among them scores.json, scores_second.json, trained_out.json and test_eyes_begun.json; the two that differ are logs that gained lines after the freeze took their digests (logs/the_freeze.log: the digest in the freeze is that of the empty file, and the log then gained its two lines; queue.log: the digest is that of its first 20,727 bytes, and the log then gained the line of the freeze's end and the line 'queue ended'). The freeze says of the two scorers: 23,748 numbers compared, largest difference 5.6e-17, agree. The two makings wrote the same bytes on this record (making_1.json and making_2.json have one SHA-256; DISCLOSURES.md, item 25, says what that shows and what not), so they agree in every row, and making 1 is the one that is quoted. Before this run the coordinator read the printed file, trained_out.json, freeze.json and, of the making, the word, the sentence names, the guard and the call of each row; nobody else has read a score`,
}
const P = E + '/protocol'
const H = E + '/harness'
const RUNS = H + '/runs'
const R = E + '/reading'
const O = E + '/report'

const lost = (stage, so_far) => ({ lost: stage, ...so_far })

const COMMON = `THE PROJECT
A research software project simulates the blood vessels of the human retina and OCT angiography (OCTA) pictures of them, to make training data with exact labels. Its owner expects simulated data to matter most for tasks in three dimensions, where people can hardly draw the truth. The first experiment in three dimensions is called 3D-1: lumen and vessel kind for every voxel, stage S on simulated volumes with ASSUMED depth physics (nobody has measured these forms on a clinical device). Its rule was fixed in writing before any training, in three texts that NOBODY CHANGES: the protocol, version 2 (${P}/protocol.md, SHA-256 ${A.protocol_sha256}), addendum 1 (${P}/addendum_1.md, SHA-256 ${A.addendum_1_sha256}) and addendum 2 (${P}/addendum_2.md, SHA-256 ${A.addendum_2_sha256}). Where they differ, the later text holds.

WHERE THINGS STAND
The training queue of stage S has ENDED. The harness froze the scores (${RUNS}/scores.json, scores_second.json, freeze.json; with step 11: scores_step_11.json), held its two scorers against each other, and its command print_scores.py ran the two makings of the reading (${R}/a/read.py, ${R}/b/read.py, fixed by digests in ${H}/reading.sha256 before any test eye was read), held them against each other blind and printed the scores and the words. What it printed: ${A.printed}. The making that holds: making ${A.holds} (${RUNS}/makings/making_${A.holds}.json; the other lies beside it). Step 11 (seeds 3 and 4): ${A.step_11}. What the project's coordinator says of the run: ${A.coordinator_says}
The reading is laid down in ${R}/records/FORMAT.md (what a reading reads, what a making gives, the names of the sentences), its silences in ${R}/SILENCES.md and in the coordinator's amendment on them (${E}/COORDINATOR.md, the amendment that decides the silences of the reading). How the reading was fixed, and what the step that fixed it could not settle, stands in ${R}/fixed.json (its for_the_coordinator, points 5 to 9, and its list 'for the report'); the list of silences for the report is ${R}/SILENCES.md (64 places). What was not as planned stands in ${E}/DISCLOSURES.md (25 items: items are added, none rewritten; the last two are on the two makings themselves). The mend of the harness's step 11 and when it may be put in place stand in the coordinator's amendment A27. The gate's file ${E}/gate/gate.json holds what the harness checked before the queue (its step 7 has the word on 'anatomy': whether the tube fields are matched to the training eyes).

WHAT THE READING GAVE, AND WHAT THAT ASKS OF THIS REPORT
Every row has the word 'not decided: not trained out'. The guard 'trained out' gave it (protocol, 4.2, amendment A10; section 5, the first of the three guards): by ${RUNS}/trained_out.json the arm R, which every row reads, was not trained out at 2,000 steps and not at 4,000 steps either, and neither was H at 4,000; the file holds the two losses and the ratio of every arm at both steps, and the line. So this report has NO pass and NO fail to tell. Its centre is the guard: what it asks, in plain words; why it was fixed before any training; the losses and the ratios of every arm at both steps beside the line, and how near each lies to it; and what the fixed texts say follows from this word, for each row and for the steps after stage S. The texts ask that the report gives the numbers of both sets of runs (2,000 and 4,000 steps): it gives them, in tables, each under a sentence that says that the guard gives these numbers no word.
NO SENTENCE of the report or of the summary reads a difference between two arms, or between an arm and a rule, as a finding, a trend, a hint or as what the word 'would have been': not 'R was ahead of N', not 'the networks beat the rules', not 'the pattern suggests', not 'as expected'. A reader who wants to compare can read the tables; the report does not do it for them, and it does not order the arms by a score. What the report may say beyond the word, because it is no comparison between arms: that the queue, the two scorers, the freeze and the two makings ran as they were fixed; what the guard measured; what a 'not decided' leaves open; that the two test eyes were read once and their scores printed, so that they are no longer unseen for whatever follows; and what the texts name as the next step or as never done. The report does NOT design a next experiment: where the texts are silent on what follows, it says that they are silent, and leaves the choice to the owner.

THIS RUN WRITES THE REPORT of stage S for the project's owner, who wants the whole before the parts, in plain words and short sentences. The report says what was asked, what the fixed rule answers, and how far the answer reaches: it is a result on SIMULATED volumes with assumed depth physics, on eight prototype eyes (five to train, one for thresholds, two to test), and says nothing yet about real volumes.

WHAT A REPORT OF THIS EXPERIMENT MUST NEVER DO
- Give a word (pass, fail, not decided, shortcut, anatomy) that the fixed reading did not give, or soften or sharpen one. The words are those of making ${A.holds}, to the letter, with the sentences that FORMAT.md 2.9 names for them, and each sentence is quoted from the fixed text that it stands for.
- Report a number that is not in the frozen files, or round so that a comparison reads differently from its test. Every number in the report can be traced to a file and a key.
- Say 'anatomy' or 'the eye model' of the comparison of R with N where the gate says the tube fields are not matched: the report then says 'tubes with more vessel voxels', as the texts ask.
- Hide a departure: every item of DISCLOSURES.md is in the report, each in one or two plain sentences, the gravest first.
- Claim anything about real OCTA, about clinical devices or about pre-training on real data. Stage R (real volumes) has not begun.
- Add a score, a sum of scores or a ranking that the protocol does not hold.

CLOSED, to everybody, for good: every file of the test eyes 6007 and 6008 themselves (volumes, truth, pictures: ${H}/cache and ${H}/cache_few); ${H}/runs_trial, ${H}/rules_trial.log, ${H}/kept_for_the_record and everything under ${N}/three_d/exp1_kept (trial runs of before the rule; their scores are not results); every real picture, array or label of any data set; ${N}/octa/data; ${N}/octa/eval; everything under ${N}/octa/round3. NOBODY runs evaluate.py, rules.py, run_queue.py, freeze.py or print_scores.py, in any form: you read files. FROZEN BY DIGESTS (${H}/reading.sha256): every file of ${R}/a, ${R}/b and ${R}/records and ${P}/power_of_the_rule.py. Run no Python file that lies there, not even a test, and let no tool write beside them (no cache, no compiled file): read them, or work on a copy under your own folder. OPEN now: ${RUNS} (the frozen records of the queue), ${R}, ${E}/gate/gate.json and gate/report.md, the texts, COORDINATOR.md, DISCLOSURES.md, the harness's code and README.

PLACES AND MACHINE
- Your work goes under ${O} (make it) and nowhere else. Nothing goes into the repository /home/user/vivarium_eye_vessels and no git command changes anything. No file of ${H}, ${R}, ${P} or ${E}/gate is changed by anybody in this run; ${RUNS} is read only.
- Python: /opt/vev/bin/python -B (numpy, pandas, matplotlib and the standard library). Four processors shared with other runs: everything at nice -n 15, one process at a time. Disk: look with df -m ${N} before writing more than 20 MB; below 8,300 MB free write nothing and say so. ${O} stays under 20 MB.
- Read the clock (date -u) in the same step as any time you write. Foreground sleep is blocked.
- If a tool or a safeguard refuses something, do not work around it; say what was refused, in your result.

RULES FOR WHAT YOU WRITE
- Plain words, short sentences, no jargon that is not explained once. No word about how the work was organised goes into the report: no 'agent', no 'workflow', no name of an AI product. 'A second reader', 'a maker of the reading', 'the coordinator' are the words.
- Invent nothing. Tell what is measured from what is assumed and from what is suggested. Where the texts or the files do not hold something, say that it is not known.
- Every stage writes its result IN FULL as JSON to the file its task names before it returns; the next stage reads that file.`

const STAGE = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    in_three_sentences: { type: 'string' },
    files: { type: 'array', items: { type: 'string' } },
    count: { type: 'integer', description: 'the number of items of the kind the task asks for (obligations, numbers, findings)' },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    not_done: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'in_three_sentences', 'files', 'count', 'for_the_coordinator', 'not_done', 'not_checked', 'refused_by_a_safeguard'],
}

const ATTACK = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    list_for_the_writer: { type: 'string' },
    in_three_sentences: { type: 'string' },
    findings: { type: 'integer' },
    findings_that_change_what_a_reader_takes_away: { type: 'integer' },
    the_gravest: { type: 'array', items: { type: 'string' } },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'list_for_the_writer', 'in_three_sentences', 'findings', 'findings_that_change_what_a_reader_takes_away', 'the_gravest', 'for_the_coordinator', 'not_checked', 'refused_by_a_safeguard'],
}

const CHECK = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    verdict: { type: 'string', enum: ['the report may go to the owner', 'the report may go to the owner once the listed points are mended', 'not yet'] },
    in_three_sentences: { type: 'string' },
    numbers_traced: { type: 'integer' },
    numbers_that_did_not_trace: { type: 'array', items: { type: 'string' } },
    words_held_against_the_making: { type: 'string' },
    points_left: { type: 'array', items: { type: 'string' } },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'verdict', 'in_three_sentences', 'numbers_traced', 'numbers_that_did_not_trace', 'words_held_against_the_making', 'points_left', 'for_the_coordinator', 'not_checked', 'refused_by_a_safeguard'],
}

// ---------------------------------------------------------------------------------------------
phase('Obligations')

const obligations = await agent(`${COMMON}

YOUR TASK: WHAT THE REPORT MUST HOLD, AS A NUMBERED LIST. You write no report. Your folder: ${O}/obligations.
Read the three fixed texts whole (the later text holds), the coordinator's amendments in ${E}/COORDINATOR.md, ${R}/records/FORMAT.md (its parts 1.7, 2.9 and 2.10), ${R}/SILENCES.md, ${R}/README.md, ${R}/fixed.json (for_the_coordinator and the list for the report) and ${E}/DISCLOSURES.md. Write ${O}/obligations.md: every sentence that says what the report states, prints, gives beside a word, or must not say, each with a number, the file and section, the words quoted exactly (search the file for them before you write them down), and what it asks in one plain line. Among them: the sentence that each word of each row carries (by the names of FORMAT.md 2.9, each with the text it stands for); what is printed beside a row (the rows 'all', 'wide' and 'capillary' with their recall; K2 in both forms and the share of the largest run; the rate e with its parts; the area under precision and recall; 2D-P beside 2D-V; R0 beside R; N with the thresholds of eye 6006); what a 'no' would have caught nine times in ten; the guard 'trained out' with the losses; the cuts; seeds 3 and 4; the word on 'anatomy' with the percentage and the number of tubes a field and the share at 30 um; in how many volumes a score was no number; the two scorers and the two makings (where they agreed, where not, who decided); the silences and the two readings of the four places; every item of DISCLOSURES.md; what the texts say the result does NOT show; what follows for the next steps by the texts (which volume may be written into the package after which word).
Write your result in full to ${O}/obligations.json (count: the number of obligations) and return the summary asked for. About forty minutes.`, { label: 'report:obligations', phase: 'Obligations', schema: STAGE })
if (!obligations) return lost('report:obligations', {})

// ---------------------------------------------------------------------------------------------
phase('Numbers')

const [tables, third] = await parallel([
  () => agent(`${COMMON}

YOUR TASK: THE TABLES, from the frozen files, by a script that anybody can run again. Your folder: ${O}/tables.
1. ${O}/tables/make_tables.py: reads ${RUNS}/makings/making_${A.holds}.json (the reading that holds), ${RUNS}/scores.json (and scores_step_11.json where step 11 ended), ${RUNS}/trained_out.json, test_eyes_begun.json, freeze.json, ${RUNS}/rules/rules.json, and ${E}/gate/gate.json, and writes ${O}/tables/numbers.json and ${O}/tables/tables.md. It computes NO test and no word: those are the making's, copied. It may compute means of what the files hold where an obligation asks for a number that no file holds as such (say which, and how).
2. tables.md, for every row S1, S2, S2x, S3, S4, S4-K, S5: the word (three seeds, five seeds where trained), the sentence names, every comparison with its two arms, the score, the d_i, mean and standard deviation, margin and bound, which tests hold, what a 'no' would have caught nine times in ten, the keys of 'extra', the two readings where given, the guard 'trained out' for each arm with its losses, the steps the row was read at, the cut. Then: the main scores of every run by arm and seed for the names that print_scores.py shows; the seven rules with the best rule of each number; the rows beside (wide, capillary, recalls); the rate e with its parts; K2 in both forms with the share of the largest run and the runs; P on the three labels with its floor; N with both threshold sets; R0 beside R; 2D-P beside 2D-V; per eye (6007, 6008) where the texts ask for it; in how many volumes each score that a row reads was no number (count it from per_volume); from the gate: the word on 'anatomy', the class voxels of tube fields and eyes, the tubes a field; from the freeze: that the two scorers agree and to what, the digests.
3. Every number in numbers.json has beside it the file and the key path it came from. Numbers are written with the digits the file holds; tables.md rounds to four decimals and never so that a test would read differently (where a mean is within 0.0005 of its margin or bound, print six decimals and say so).
4. Run it twice: the same bytes. Hold ten numbers of tables.md against the files by hand and list them.
The list of obligations is ${O}/obligations.md: every number that an obligation asks for is in the tables or is named as not held by any file.
Write your result in full to ${O}/tables.json (count: the numbers in numbers.json) and return the summary asked for. About fifty minutes.`, { label: 'report:tables', phase: 'Numbers', schema: STAGE }),
  () => agent(`${COMMON}

YOUR TASK: COMPUTE THE DECIDING NUMBERS AGAIN, BY A THIRD HAND. You have not seen either making of the reading and you do NOT open ${R}/a or ${R}/b (their code) nor ${O}/tables; you may read ${R}/records/FORMAT.md, part 1 (where a score stands in the files) and the fixed texts. Your folder: ${O}/third.
1. From section 5 of the protocol as the addenda have it, write down in your own words, before you open any file of scores: for each row S1, S2, S2x, S3, S4, S4-K and S5, which differences decide its word, with margin and bound, and the three tests on the d_i (counts, stays, within), with the standard deviation on n - 1.
2. ${O}/third/again.py: reads ${RUNS}/scores.json (and scores_step_11.json where step 11 ended), ${RUNS}/rules/rules.json for the best rule, trained_out.json and test_eyes_begun.json, and computes for every deciding difference the d_i, the mean, the standard deviation and the tests, and the word of each row by your reading of the text. Plain floating point is enough; say where a mean lies within 1e-9 of a margin or a bound.
3. Hold your numbers and words against ${RUNS}/makings/making_1.json and making_2.json: every d_i, mean and standard deviation to 1e-9, every test, every word. A difference is a finding: read the text again and say whether you or the making is right, with the sentence. Where you differ only because the text is silent, say which silence of ${R}/SILENCES.md it is.
4. Hold the scores that the reading reads against the second scorer (${RUNS}/scores_second.json; its keys differ: find the same volumes) for at least three runs of every arm: the same to 1e-6? And hold the main scores of three runs against the mean of their per_volume numbers.
5. Hold ${RUNS}/scores.json and, where it stands, scores_step_11.json against the digests that ${RUNS}/freeze.json holds for them (sha256sum): the same?
6. THE GUARD 'TRAINED OUT', which gave every row its word: write down from the protocol (4.2, with what addendum 2 says of the loss in its section 1.6) what the line reads, before you open a record. Then find in the folders of the runs of seed 0 (${RUNS}/R_s0, R_s0_4000, R_s0_8000 and the same of H, N, Z, X, R0, 2D-V, 2D-P, where they stand) the record of the loss on the fixed set of 64 windows that each training wrote (the harness's README and train.py say where), compute every ratio yourself and the word of every arm at 2,000 and at 4,000 steps, and hold them against ${RUNS}/trained_out.json and against the entry trained_out of every row of the making: the same losses, the same ratios, the same words? Is the twin of an arm the run that the text names (seed 0 again, the same data, the schedule stretched)? Say for each arm how far its ratio lies from the line, and whether any ratio lies so near the line that the last digits of a loss decide the word. Which rows read which arms, by the text, and does every row that the making gives this word read an arm that was not trained out at the steps it is read at?
Write your result in full to ${O}/third.json (count: the numbers you held against the makings) and return the summary asked for. About fifty minutes.`, { label: 'report:third', phase: 'Numbers', schema: STAGE }),
])
if (!tables) return lost('report:tables', { obligations, third })

// ---------------------------------------------------------------------------------------------
phase('Write')

const write = await agent(`${COMMON}

YOUR TASK: WRITE THE REPORT. Your folder: ${O}. What you have: the obligations (${O}/obligations.md), the tables (${O}/tables/tables.md, numbers.json; result ${O}/tables.json)${third ? ', what a third hand found when it computed the deciding numbers again (' + O + '/third.json)' : '. THE THIRD HAND RETURNED NOTHING: the report says that the numbers were computed by the two makings of the reading and not a third time'}, the making that holds, FORMAT.md, SILENCES.md, COORDINATOR.md, DISCLOSURES.md, the gate's file, the texts.
1. ${O}/report.md, in this order: (a) IN BRIEF, at most 200 words: what was asked, what the rule answers (the word, and that it is the same for every row, with the one plain reason), what that means for each of the five questions in one plain sentence each, and how far that reaches. Then, BEFORE the answers, a section THE GUARD 'TRAINED OUT': what it asks and why it stood before any training, a table of every arm with its two losses, its ratio and its word at 2,000 and at 4,000 steps beside the line, which rows each arm enters, and the sentences of the fixed texts that say what follows, quoted. In THE ANSWERS every table of scores and differences stands under one sentence that says that the guard gives these numbers no word, and no sentence there compares two arms. (b) WHAT WAS DONE: the volumes, the families of depth physics and that each is an assumption, the arms, the seeds, the eyes, what was fixed beforehand and when, in half a page. (c) THE ANSWERS, one section a row (S1, S2 with S2x, S3, S4 with S4-K, S5): the question in plain words; the word; the sentence or sentences of the fixed text that the word carries, quoted; the numbers that decide it as a small table (arms, score, d_i, mean, SD, margin, which test holds); what stands beside (the rows, the recalls, K2 in both forms, the rate e, 2D-P, R0, N with the other thresholds); what a 'no' would have caught nine times in ten, in words ('a difference of X or more would have been seen'); what the word does not show. (d) THE GUARDS: trained out, the cuts, seeds 3 and 4, the two scorers, the two makings. (e) THE LIMITS: simulated volumes and assumed physics; eight prototype eyes that are not the package's; about 32 vessels in two test eyes for the kind of vessel; the 2D references see 4.5 times the A-scans; the tube fields and the word 'anatomy'; whatever else the texts name. (f) WHAT WAS NOT AS PLANNED: every item of DISCLOSURES.md, the gravest first, one or two sentences each, none left out. (g) THE SILENCES: where the texts did not decide and what was taken, with the four places of two readings. (h) WHAT FOLLOWS by the texts: which next step each word opens or closes (the volume in the package; stage R on real volumes, which waits for the owner's data).
2. ${O}/summary_for_the_owner.md: at most 250 words, the whole before the parts, no number that is not needed, the words of the rule unchanged. It says plainly: the experiment as it was fixed could not answer its questions, and why (the guard, in one sentence a layman follows); what stands all the same and is no comparison between arms (the queue, the two scorers, the freeze and the two makings ran as fixed; what the guard measured about how long the networks need); what is spent (the two test eyes were read once); and what the fixed texts say comes next, or that they are silent. No sentence of it compares two arms.
3. ${O}/met.md: for every obligation of obligations.md, its number and the place in the report that meets it, or 'not met' with the reason.
A figure is welcome only if it makes one comparison plainer than its table; if you draw one, with matplotlib into ${O}/figures/, simulated training or test SCORES only (no picture of a test eye), every number in it from numbers.json.
Write your result in full to ${O}/write.json (count: the obligations met) and return the summary asked for. About sixty minutes.`, { label: 'report:write', phase: 'Write', schema: STAGE })
if (!write) return lost('report:write', { obligations, tables, third })

// ---------------------------------------------------------------------------------------------
phase('Attack')

const [claims, missing] = await parallel([
  () => agent(`${COMMON}

YOUR TASK: ATTACK EVERY CLAIM OF THE REPORT. You wrote none of it and change none of it. Your folder: ${O}/attack_claims. READ FIRST the two notes of the coordinator in ${O}: NOTE_FROM_THE_COORDINATOR_0339.md and NOTE_FROM_THE_COORDINATOR_0445.md. In short: DISCLOSURES.md has 27 items, not 25 (two were added on points that the first step of this report found), COORDINATOR.md has an amendment A28 with the hold after printing, and the page for the owner is a built file (its source is ${O}/build/owner/for_the_owner.md). A restart of the machine cut the two readers before you ten minutes into their work; nothing of theirs is taken over. The report: ${O}/report.md and ${O}/summary_for_the_owner.md; the tables: ${O}/tables/numbers.json, tables.md; the making that holds: ${RUNS}/makings/making_${A.holds}.json; the frozen scores; the texts.
THE GRAVEST FAULT THAT THIS REPORT CAN HAVE: a difference between two arms, or between an arm and a rule, told as a finding, a trend or a hint although every row has the word 'not decided: not trained out'. Look for every such sentence, the soft ones too ('ahead', 'higher', 'better', 'beat', 'gap', 'suggests', 'promising', 'as expected', 'consistent with', 'would have'), in the report, in the summary, in the captions and in what a table's title or order says; each is a finding that changes what a reader takes away. And the opposite fault: a sentence that makes the outcome sound like a failure of the simulated data or of the networks, which the word does not say either.
Go through the report sentence by sentence. For each sentence that states a result, a number, a word, a cause or a consequence: is the word the making's, to the letter? Is the number in numbers.json, and through it in a frozen file (open the file for every number of the sections IN BRIEF and THE ANSWERS)? Does the sentence say more than its test shows (a 'not decided' told as a trend; a pass told as a size of effect; 'the network learned anatomy'; 'works on real scans'; 'better' without the margin)? Is a quoted sentence of a fixed text in that text, word for word? Is 'anatomy' used where the gate forbids it? Is a rounding kind to a hoped-for reading? Does the summary say anything the report does not bear? Would a hostile reader find a sentence that the files refute?
Write ${O}/attack_claims/for_the_writer.md: each finding with the sentence, what the files or the texts say (file, key or section, exact words), and the sentence that would be true. Mark the findings that change what a reader takes away.
Write your result in full to ${O}/attack_claims.json and return the summary asked for. About forty-five minutes.`, { label: 'report:attack-claims', phase: 'Attack', schema: ATTACK }),
  () => agent(`${COMMON}

YOUR TASK: FIND WHAT THE REPORT LEAVES OUT. You wrote none of it and change none of it. Your folder: ${O}/attack_missing. READ FIRST the two notes of the coordinator in ${O}: NOTE_FROM_THE_COORDINATOR_0339.md and NOTE_FROM_THE_COORDINATOR_0445.md. In short: DISCLOSURES.md has 27 items, not 25 (two were added on points that the first step of this report found), COORDINATOR.md has an amendment A28 with the hold after printing, and the page for the owner is a built file (its source is ${O}/build/owner/for_the_owner.md). A restart of the machine cut the two readers before you ten minutes into their work; nothing of theirs is taken over. The report: ${O}/report.md, summary_for_the_owner.md, met.md; the obligations: ${O}/obligations.md; DISCLOSURES.md; SILENCES.md; COORDINATOR.md; the gate's file; the texts.
1. Every obligation: is it met where met.md says, in substance and not by a passing word? Read the texts yourself for obligations that the list may have missed (the list was written by one hand): a sentence of the texts that asks something of the report and is not in the list is a finding.
2. Every item of DISCLOSURES.md: is it in the report, and is it told so that a reader understands what happened and what it may have touched? An item that is softened is a finding.
3. Every silence and each of the four places of two readings: in the report, with both readings where the texts ask for both?
4. What would the owner, a scientist who has not read the protocol, ask after reading the summary, that the report does not answer? Among it, for this outcome: why the guard is there, how near the arms lay to its line, what the texts say follows from 'not decided: not trained out' (read section 5's table and 4.2 yourself, and addendum 1 on R0 and stage R, and addendum 2), whether the test eyes can be used again, and what was learned that is no comparison between arms. What would a reviewer from machine learning ask (the size of the networks, the number of eyes, the thresholds, the seeds, what the rules are), and a reviewer from ophthalmic imaging (what the depth physics are and that they are assumed, the voxel size, the kind of device)?
5. Is anything in the report that the texts say is NOT to be given (a word on a row whose guard failed, a number of a trial run, a score of a test eye that is not in the frozen files)?
Write ${O}/attack_missing/for_the_writer.md, each finding with the place and what has to be added or taken out. Mark the findings that change what a reader takes away.
Write your result in full to ${O}/attack_missing.json and return the summary asked for. About forty-five minutes.`, { label: 'report:attack-missing', phase: 'Attack', schema: ATTACK }),
])

// ---------------------------------------------------------------------------------------------
phase('Fix')

const fix = await agent(`${COMMON}

YOUR TASK: MEND THE REPORT FROM WHAT ITS READERS FOUND. The report: ${O}/report.md, summary_for_the_owner.md, met.md (keep a copy of each as it stands in ${O}/before_the_fix/). BOTH ARE BUILT FILES: the prose of report.md stands in ${O}/build/parts and ${O}/build/build_report.py makes report.md from it (with the quotes that it holds against their files, and the tables); the page for the owner stands in ${O}/build/owner/for_the_owner.md and ${O}/build/build_owner_page.py makes summary_for_the_owner.md from it (at most 250 words). You mend the sources and build; you write neither file by hand (the tool that writes files refuses files of that kind, and that is no reason to take another route). Read the THREE notes of the coordinator in ${O} first (NOTE_FROM_THE_COORDINATOR_0339.md, _0445.md and _0517.md). The readers asked rulings of the coordinator, and they are written: ${E}/COORDINATOR.md, amendment A29 (eight points: how the reads of the test eyes are told; a signal volume is not earned; stage R and the coordinator's ruling; the column 'caught nine times in ten' and what an empty cell is; the ratios of seeds 1 and 2; what a twin is; smaller points). Where a finding and a ruling of A29 meet, the ruling holds. ${E}/DISCLOSURES.md has 30 items now (28, 29 and 30 are new and answer findings of the readers), not the 25 of the order above: all 30 are in the report. A first mender was stopped five minutes into this task so that the rulings could be written; it had made the copies in ${O}/before_the_fix/ and changed nothing: keep those copies as they are. ${claims ? 'One reader attacked every claim: ' + O + '/attack_claims/for_the_writer.md.' : 'THE READER OF THE CLAIMS RETURNED NOTHING: say so in your result; that part was not read.'} ${missing ? 'Another looked for what is left out: ' + O + '/attack_missing/for_the_writer.md.' : 'THE READER FOR WHAT IS MISSING RETURNED NOTHING: say so in your result.'} ${third ? 'A third hand computed the deciding numbers again: ' + O + '/third.json; where it differs from the making, the report says so in its section on the guards, with both numbers and whose reading of the text each is.' : ''}
For every finding: open the file or the text yourself. If the reader is right, change the report; if not, leave it and say why with the file or the sentence. Write ${O}/fix.md: every finding with 'changed' and the new sentence, or 'not changed' and the reason. Then read the whole report once more from the top as its owner would, and the summary last: no word of the rule changed, no number without a file, no item of DISCLOSURES.md missing.
Write your result in full to ${O}/fix.json (count: the findings changed) and return the summary asked for. About forty-five minutes.`, { label: 'report:fix', phase: 'Fix', schema: STAGE })
if (!fix) return lost('report:fix', { obligations, tables, third, write, claims, missing })

const check = await agent(`${COMMON}

YOUR TASK: THE LAST CHECK BEFORE THE REPORT GOES TO THE OWNER. You wrote none of it and change none of it. Your folder: ${O}/check. The report as mended: ${O}/report.md, summary_for_the_owner.md; what was found and what was done: ${O}/attack_claims/for_the_writer.md, ${O}/attack_missing/for_the_writer.md, ${O}/fix.md; the tables; the frozen files; the making that holds.
1. THE WORDS: every word of every row in the report and in the summary against ${RUNS}/makings/making_${A.holds}.json, to the letter; the sentence names against FORMAT.md 2.9.
2. NUMBERS: trace EVERY number of the summary and of the section IN BRIEF, and at least forty more spread over the report, to a frozen file and its key (open the file). List each with its file and key; list those that do not trace.
3. THE FIX: every finding marked 'changed' is changed as said; every 'not changed' has a reason that the files or the texts bear out. A finding that changes what a reader takes away and was not changed without a good reason: the verdict is 'not yet'.
4. DISCLOSURES: count the items in DISCLOSURES.md and in the report.
5. Read the summary as someone who will repeat it to others: is every sentence of it true by the files, and is the limit (simulated, assumed physics, prototype eyes) in it?
6. THE WORD AGAINST THE PROSE: read the report and the summary once more only for sentences that compare two arms, or an arm and a rule, as a finding, a trend or a hint. One such sentence left: the verdict is 'not yet'. And count the items of DISCLOSURES.md once more: 30 (the three notes of the coordinator in ${O}, NOTE_FROM_THE_COORDINATOR_0339.md, _0445.md and _0517.md, say why not the 25 of the order above; read them first).
7. THE RULINGS: the readers asked rulings of the coordinator, which stand in ${E}/COORDINATOR.md, amendment A29 (eight points). Hold the mended report and the page for the owner against each of the eight: is it met, to the letter where it gives words? A point that is not met is a point left; the first three not met in the page for the owner make the verdict 'not yet'.
Write your result in full to ${O}/check.json and return the summary asked for. About forty minutes.`, { label: 'report:check', phase: 'Fix', schema: CHECK })
if (!check) return lost('report:check', { obligations, tables, third, write, claims, missing, fix })

return { obligations, tables, third, write, claims, missing, fix, check, verdict: check.verdict }
}
