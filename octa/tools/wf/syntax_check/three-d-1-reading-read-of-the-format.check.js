async function __wf(args, agent, parallel, pipeline, phase, log, budget, workflow) {
const meta = {
  name: 'three-d-1-reading-read-of-the-format',
  description: 'Experiment 3D-1: the written format of the reading and its twenty silences read against the fixed texts by two readers who wrote none of it, their findings attacked by a third, for the coordinator to decide before the reading is fixed',
  phases: [
    { title: 'Read', detail: 'two readers apart: the format cell by cell against the texts; the silences attacked and unlisted ones hunted' },
    { title: 'Refute', detail: 'a third hand tries to refute every finding from the texts and writes what stands' },
  ],
}

// args: { scratch, protocol_sha256, addendum_1_sha256, addendum_2_sha256, harness_says }
const N = args.scratch
const E = N + '/three_d/exp1'
const P = E + '/protocol'
const H = E + '/harness'
const R = E + '/reading'
const ROUNDS = args.rounds || 3

const lost = (stage, so_far) => ({ lost: stage, ...so_far })

const COMMON = `THE PROJECT
A research software project simulates the blood vessels of the human retina and OCT angiography (OCTA) pictures of them, to make training data with exact labels. Its owner expects simulated data to matter most for tasks in three dimensions, where people can hardly draw the truth. The first experiment in three dimensions is called 3D-1: lumen and vessel kind for every voxel, stage S on simulated volumes. Its rule was fixed in writing before any training, in three texts that NOBODY CHANGES: the protocol, version 2 (${P}/protocol.md, SHA-256 ${args.protocol_sha256}), addendum 1 (${P}/addendum_1.md, SHA-256 ${args.addendum_1_sha256}) and addendum 2 (${P}/addendum_2.md, SHA-256 ${args.addendum_2_sha256}). Where they differ, the later text holds. The volume maker (${E}/volumes) and the training harness (${H}) are built, read by people who built neither, and gated.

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
What the harness asks of the reading, as the one who brought addendum 2 into it and the gate after it report: ${args.harness_says}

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

const F = R + '/read_of_the_format'

const SIDE = `THIS IS A SIDE RUN, beside the run described above. That run is at work now: its first stage wrote the format and the made-up records (${R}/records, result ${R}/records.json), and its two makers are turning the format into code in ${R}/a and ${R}/b. The format file ${R}/records/FORMAT.md, part 2, is where the reading is in fact laid down: every comparison with its arms, its score, its margin m and its bound b, which test is its 'no', which comparisons can call seeds 3 and 4, the guards, the word of every row, the sentences. One hand wrote it and nobody else has read it. ${R}/records/SILENCES.md lists twenty places where that hand found the texts silent or two-way, with the reading it took. The project's coordinator decides every silence in writing BEFORE the reading is fixed and before any test eye is read; this side run gives the coordinator what that decision needs. No score exists yet: the training queue has not reached a test eye. Nothing that you find can therefore lean on a result, and nothing may.
FOR THIS SIDE RUN, beside everything above:
- Your work goes under ${F} (make it) and nowhere else. NO stage of this side run writes ${H}/reading.sha256. You change NO file of ${R}/records and none of the harness, the protocol or the makers.
- CLOSED to you as well: ${R}/a, ${R}/b, ${R}/make_a.json, ${R}/make_b.json, ${R}/compare, ${R}/fix, ${R}/mend_*.json (the makers are at work and their code is to be compared by others; your read is of the written format and of the texts alone).
- OPEN to you: the three fixed texts whole; ${E}/COORDINATOR.md (amendments, as far as they speak of the reading); ${H}/README.md and ${H}/DEPARTURES.md; the code of the harness named above (to read; run nothing of it but, if you need a name, an import with -B that computes no score); everything under ${R}/records, the answers by construction included (${R}/records/answers, WORKED.md beside them if it stands); ${P}/power_of_the_rule.py.
- You may write a made-up record with ${R}/records/make_records.py CASE OUT into ${F}/tried/ to look at its names (2.5 MB each: remove each after use; ${F} stays under 10 MB).
- A QUOTE IS EXACT. Every sentence you give from a text stands with its file and its section, word for word, and you have found it in the file with a search for its words before you write it down. A finding without an exact quote of the text is no finding.
- 'HARDER' is the tie rule of the head of addendum 2 (quote it once at the top of your file): a word the project hopes for is harder to earn: a pass of S1, S2, S3, S4, S4-K and S5, and the words 'shortcut' and 'anatomy'. Where two readings give 'fail' and 'not decided', the word is 'not decided' and both are given.`

const READ_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    in_three_sentences: { type: 'string' },
    places_read: { type: 'integer', description: 'how many places of the format (cells, sentences, silences) were held against the texts' },
    findings_that_would_change_a_word: { type: 'integer' },
    findings: { type: 'array', items: { type: 'string' }, description: 'one line each: its number, the place in FORMAT.md or SILENCES.md, its kind, which word it changes and in which direction; the full text stands in the result file' },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'in_three_sentences', 'places_read', 'findings_that_would_change_a_word', 'findings', 'for_the_coordinator', 'not_checked', 'refused_by_a_safeguard'],
}

const REFUTE_SCHEMA = {
  type: 'object',
  properties: {
    result_file: { type: 'string' },
    file_for_the_coordinator: { type: 'string' },
    in_three_sentences: { type: 'string' },
    findings_read: { type: 'integer' },
    findings_that_stand: { type: 'integer' },
    findings_that_stand_and_change_a_word: { type: 'integer' },
    standing: { type: 'array', items: { type: 'string' }, description: 'one line each: number, place, what changes, which word, harder or easier than the format as written' },
    fallen: { type: 'array', items: { type: 'string' }, description: 'one line each with the reason' },
    the_twenty_silences: { type: 'array', items: { type: 'string' }, description: 'one line for each of the twenty: stands as taken / the other reading is the harder / the text decides / no word depends on it (shown or not shown)' },
    silences_not_listed: { type: 'array', items: { type: 'string' } },
    quotes_that_were_not_in_the_text: { type: 'array', items: { type: 'string' } },
    for_the_coordinator: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
    refused_by_a_safeguard: { type: 'string' },
  },
  required: ['result_file', 'file_for_the_coordinator', 'in_three_sentences', 'findings_read', 'findings_that_stand', 'findings_that_stand_and_change_a_word', 'standing', 'fallen', 'the_twenty_silences', 'silences_not_listed', 'quotes_that_were_not_in_the_text', 'for_the_coordinator', 'not_checked', 'refused_by_a_safeguard'],
}

const FINDING = `A FINDING is written in full in your result file and in a file of plain text beside it, each with: a number; the place in FORMAT.md or SILENCES.md (section, and the words quoted); the sentence or sentences of the fixed texts (file, section, exact words); its KIND, one of 'easier than the text' (the format lets a hoped-for word be earned where the text does not), 'harder than the text', 'other than the text' (it differs and neither is harder), 'left out' (the text asks it and the format does not carry it), 'a silence taken the easier way', 'a silence that is none' (the text decides), 'a silence not listed', 'a fault of names or numbers' (a margin, a bound, a key, an arm, a score that is not the one of the text or of the code); WHICH WORD of which row it can change and in which direction; A MADE-UP EXAMPLE in numbers (three d_i or what the place needs) on which the format as written and the text as you read it give different words or different numbers; and THE CHANGE you propose, as the exact words to put into FORMAT.md or SILENCES.md. Where you looked and found the format to be as the text, say so in one line with the place of the sentence: the coordinator needs to know what was held, not only what failed. Do not soften and do not pad: a place that is as the text is 'as the text'.`

phase('Read')

const [letter, silences] = await parallel([
  () => agent(`${COMMON}

${SIDE}

YOUR TASK: READ THE FORMAT AGAINST THE FIXED TEXTS, CELL BY CELL. You wrote none of it. Your folder: ${F}/letter (make it).
1. FROM THE FORMAT TO THE TEXTS. Read section 5 of the protocol whole first, then what the addenda change in it, and only then the format. For every row of the table in FORMAT.md 2.4 (every comparison: first, second, score, m, b, its 'no', whether it calls), every bullet of 2.2 (numbers and arithmetic), every guard of 2.5, the word of every row in 2.6 (pass, fail, not decided, and every key of 'extra' that a sentence hangs on), every sentence of 2.7 (seeds 3 and 4, five seeds, which word stands), 2.8 (the four places with two readings), every line of 2.9 (the sentence names and where each applies) and 2.10 (the words): find the sentence of the fixed texts that says it, the later text holding where they differ. Write ${F}/letter/by_the_letter.md as a table: the place in the format; what it says; the sentence of the texts with file and section, word for word; and one of 'as the text', 'harder than the text', 'easier than the text', 'other than the text', 'the text is silent here' (and whether SILENCES.md lists the place).
2. FROM THE TEXTS TO THE FORMAT. Go through section 5 of the protocol as the addenda have it, sentence by sentence, and through addendum 2, section 4, addendum 1, A.9, A.10, A.13, A.15, section C and E.6, and the coordinator's amendments named above: every sentence that asks something of the reading (a test, a margin, a guard, a word, something printed beside, a sentence attached to a word, an order in which things are decided). Where does the format carry it? A sentence that the format does not carry is a finding ('left out'), unless it is the harness's or the report's to do: then say whose.
3. THE NUMBERS. For every margin m and bound b of table 2.4, the place the number comes from, and for every comparison whether 'counts' is read at +m with the strict 'above' and 'stays' or 'within' with the loose 'at or below', as the text has it. For every 'either' and 'both', 'all four', 'in L or in U', 'in that one score': the words of the text.
4. THREE CASES BY HAND. Choose three made-up cases of ${R}/records/cases.json at edges that the format decides (one where a guard decides, one about seeds 3 and 4, one about S3 and the rate e). Work the word of the row from the fixed texts alone, with the arithmetic written out, before you open the answer of the case (${R}/records/answers); then hold yours against it. A difference is a finding, against the answer or against the format, whichever the text bears out.
${FINDING}
Write your result in full to ${F}/letter.json and return the summary asked for. About sixty minutes.`, { label: 'format:letter', phase: 'Read', schema: READ_SCHEMA }),
  () => agent(`${COMMON}

${SIDE}

YOUR TASK: ATTACK THE TWENTY SILENCES AND HUNT FOR THE ONES THAT ARE NOT LISTED. You wrote none of it. Your folder: ${F}/silences (make it).
1. EACH OF THE TWENTY of ${R}/records/SILENCES.md, one by one, in ${F}/silences/the_twenty.md: (a) Is the text silent or two-way at that place? Give the sentences, word for word. If the texts decide the matter (in section 5, in an addendum, in an amendment that addendum 2 took in), it is no silence: say what they decide. (b) Which of the two readings is the HARDER by the tie rule? Do not take the file's word for it: build a made-up example in numbers on which the two readings give different words, and say which of the two makes a hoped-for word harder to earn. Does the reading taken match? (c) Where the file says 'the tie rule does not choose' or 'no word depends on it': try to build an example in which a word, or whether seeds 3 and 4 are called, or a sentence that is attached to a word, does depend on it. If you can, the file is wrong there. (d) Is there a THIRD reading that the file does not name?
2. SILENCES NOT LISTED. Go through FORMAT.md, part 2, sentence by sentence and ask of each: which sentence of the texts says this? The format decides, among other things: the order in which the guards and the word are decided; which threshold set of arm N a row reads; at which steps a row is read when one of its arms is trained again, and what a 2D reference is read at; what a seed is 'of a comparison' when a run is missing; that a comparison of a cut arm stands with every test false; what 'word' is when seeds 3 and 4 were called and trained for one row and the same arms stand in another row that did not call; that a word decided on three seeds stands whatever five seeds say; what happens when step 11 has ended for some rows only; that S2x never calls and that the rate e never calls; that the five-seed word reads the same rule with n = 5; what 'the best rule' is and from which eye it is chosen; exact arithmetic on the decimals of the file; what is written where a number is missing. For each: the sentence of the texts, or 'no sentence' and then the two readings, an example, the harder one, and whether the format took it.
3. PART 1.7 OF THE FORMAT ('missing: what the code leaves unwritten', five points) and the list 'for_the_coordinator' in ${R}/records.json: for each point, does a sentence of the texts ask the READING for it (then the format leaves out something a making must give), or the report (then say what the report has to take from where)?
4. THE FOUR PLACES WITH TWO READINGS (FORMAT.md 2.8): is the word 'not decided' in each what the tie rule's second sentence asks, and is the other word given as the text asks? Is there a fifth place where one reading gives 'fail' and another 'not decided', or one gives 'pass' and another 'not decided', that 2.8 does not hold?
${FINDING}
Write your result in full to ${F}/silences.json and return the summary asked for. About sixty minutes.`, { label: 'format:silences', phase: 'Read', schema: READ_SCHEMA }),
])
if (!letter && !silences) return lost('format:read', {})

phase('Refute')

const refute = await agent(`${COMMON}

${SIDE}

YOUR TASK: TRY TO REFUTE EVERY FINDING, AND WRITE WHAT STANDS FOR THE COORDINATOR. Two readers, apart, held the format of the reading against the fixed texts. ${letter ? 'The one read it cell by cell: ' + F + '/letter.json and the folder ' + F + '/letter.' : 'THE READER OF THE LETTER RETURNED NOTHING: say so at the top of your file; its part was not read.'} ${silences ? 'The other attacked the twenty silences and hunted for unlisted ones: ' + F + '/silences.json and the folder ' + F + '/silences.' : 'THE READER OF THE SILENCES RETURNED NOTHING: say so at the top of your file; its part was not read.'} You wrote none of it. Your folder: ${F}/refute (make it).
1. EVERY QUOTE. For every sentence of a text that a finding rests on: search the file for its words. A quote that is not in the text, or that a neighbouring sentence or a later text (an addendum over the protocol, addendum 2 over addendum 1 and over the amendments it took in) turns round, takes the finding with it. List the quotes that were not in the text.
2. EVERY FINDING, with the intent to refute it: read the place in the texts yourself, whole section, before you read the reader's argument. A finding stands only where the words of the texts bear it out; where the texts can be read both ways it is a SILENCE, not a fault of the format, and then the question is only which reading is the harder. Work the reader's made-up example yourself: do the format as written and the reading proposed give the words that the reader says? Where the two readers disagree with each other, say which the text bears out. Default: a finding that you cannot bear out from the text falls, with the reason.
3. EACH OF THE TWENTY SILENCES gets one line: 'stands as taken'; 'the other reading is the harder' (with the example); 'the text decides' (with the sentence); or, where the file says no word depends on it, whether that was shown or an example was found against it.
4. WHAT STANDS, for the coordinator, in ${F}/for_the_coordinator.md, in plain words and in this order: (a) findings that change a word in the direction EASIER (the format as written lets a hoped-for word be earned where the text or the harder reading does not): these are the ones that must not be left; (b) findings that change a word in another direction; (c) silences not listed, each with both readings and the harder one; (d) what is left out and whose it is (the reading's, the harness's, the report's); (e) faults of names and numbers; (f) what fell and why, one line each. For each of (a) to (e): the exact words to put into FORMAT.md and SILENCES.md, which made-up cases and answers by construction would change or have to be added, and a made-up example in numbers. You change no file of ${R}/records yourself.
5. Say plainly what nobody in this side run has read: which sections of the format, which texts.
Write your result in full to ${F}/refute.json and return the summary asked for. About fifty minutes.`, { label: 'format:refute', phase: 'Refute', schema: REFUTE_SCHEMA })
if (!refute) return lost('format:refute', { letter, silences })

return { letter, silences, refute }
}
