"""Write the result of the last check in full (report/check.json). Reads the outputs of the scripts of report/check."""
import json, subprocess, os
BASE = '/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/three_d/exp1'
now = subprocess.run(['date', '-u', '+%Y-%m-%dT%H:%M:%SZ'], capture_output=True, text=True).stdout.strip()
nt = json.load(open(BASE + '/report/check/numbers_traced.json'))
traced = [o for o in nt['all'] if o['printed'] != "seed 0 of the table is the guard's own"]
assert all(o['traces'] for o in traced)
by_place = {}
for o in traced: by_place[o['where']] = by_place.get(o['where'], 0) + 1
fixp = json.load(open(BASE + '/report/check/fix_pieces.json'))
quotes = json.load(open(BASE + '/report/check/quotes.json'))

every_trained = ("'the queue scored every trained network on them once' (the page; the brief: 'The queue scored every trained network on the two test eyes once'; D.6, its head, and 'Every run was scored on eyes 6007 and 6008 once'; F, item 28; H.5). "
    "By the files: harness/runs/scores.json -> runs holds 42 runs; harness/runs/freeze.json -> files names 50 files weights.pt; harness/runs/queue.log has 50 lines 'end train' and 42 lines 'end test eyes <run>'. "
    "The eight trained networks without scores are the twins that only the guard reads: R0_s0_4000, 2D-P_s0_4000 and the six twins of 8,000 steps (R, H, N, Z, X, 2D-V). 'Once' traces; 'every trained network' is 42 of 50. "
    "The report says so itself in B ('A twin of 8,000 steps has no scores') and in THE GUARD ('Their twins of 4,000 steps have no scores'). The words are those of amendment A29, point 1, and of item 28 of DISCLOSURES.md.")

verdict = 'the report may go to the owner once the listed points are mended'
three = ("Every word of every row in the report and on the page is that of making 1 to the letter, every number that was traced (135 one by one, and 4,842 table cells by script) stands in its file under its key, all 30 items of the disclosures are told, the eight rulings of A29 are met, and no sentence reads a difference between two arms, or an arm and a rule, as a finding, a trend or a hint. "
         "One sentence of the page does not hold to the letter by the files: 'the queue scored every trained network on them once', where 42 of the 50 trained networks were scored (the eight twins that only the guard reads have no scores); the words are those that A29, point 1, gives, so the coordinator mends them or rules what they mean. "
         "Nothing else holds the report back: of the 53 findings 51 are changed as said, one in part and one not, each with a reason that A29 bears out, and no finding that changes what a reader takes away was left.")

words = {
 'held': "The table of the seven rows in C ('How to read this section'), the table of rows and arms in THE GUARD, the two tables of the arms (THE GUARD, B), the seven guard tables of the rows, the 14 lines of the guard's own table and 'The word' of each row: 402 cells and words, none apart (report/check/check_words.py).",
 'word_of_every_row': {r: 'not decided: not trained out' for r in ('S1', 'S2', 'S2x', 'S3', 'S4', 'S4-K', 'S5')},
 'other_keys': "word_on_three_seeds the same word in all seven; word_on_five_seeds null; read_at_steps 4000; cut 0; seeds_3_and_4 called false, arms none, trained false; two_readings empty; comparisons_on_five_seeds null: as the report prints them.",
 'on_the_page': "The page gives one word, `not decided: not trained out`, for all seven rows, to the letter, and 'No pass, no fail'. It gives no other word of a row.",
 'keys_of_extra_that_hold_the_guards_word': "S4 -> extra -> word_with_thresholds_from_eye_6006, S4-K -> extra -> wiring and depth hold 'not decided: not trained out' and the report says so; S3 -> extra -> shortcut is null and the report says 'The word shortcut was not given: the making's key for it is null'.",
 'no_word_that_the_reading_did_not_give': "The words in backticks in both files are: not decided: not trained out; trained out; not trained out; and, inside quotations of the format, fail, not decided and trained out: not checked. No pass, no fail and no plain 'not decided' is given to a row anywhere. None of the making's keys that hold outcomes of tests is printed; the report names them without their values (A29, point 8).",
 'sentence_names': "27 names in the seven rows (4, 4, 2, 4, 6, 4, 3), 15 different. Each is a name of FORMAT.md 2.9 of a kind that the guard's word carries (marked 'always', or one of the last six: rows_disagree_in_sign and read_at_4000_steps); every 'always' sentence of each row is named; the order is that of 2.9. The report carries exactly these, in the making's order, under 'The sentences that the word carries' of each row.",
 'rows_disagree_in_sign': "Making 1 has the key true for S1 R-rule.U.all (both sets of runs), S3 X-Z.L.all and X-Z.U.all (runs of 4,000 steps) and S4 R-N.L.all and R-N.L.all.eye6006 (both sets). The report says it of exactly these, in the sentence of the word, and reads nothing from it.",
 'each_sentence_quoted_from_its_fixed_text': "Yes for 14 of the 15 names: the passages stand word for word in the text and under the section that the report names (protocol, section 5 and 4.2; addendum 1, A.9, A.10, A.13, B.7; addendum 2, 1.1 and section 3). The fifteenth, read_at_4000_steps, is told in the report's own words in each row; the passage of the fixed text that it stands for (protocol, 4.2: 'the report gives both sets of numbers') is quoted once, in THE GUARD, and pointed to in C, 'How to read', point 1.",
 'quotations': "All %d passages in quotation marks of the report stand word for word in a text of the experiment (protocol, the two addenda, FORMAT.md, SILENCES.md, COORDINATOR.md, DISCLOSURES.md); the page has none. The section that the report names was looked up for 35 of them and is right." % quotes['report.md']['passages'],
}

numbers = {
 'traced_one_by_one': len(traced), 'by_place': by_place,
 'of_the_page': [o for o in traced if o['where'] == 'page'],
 'of_the_brief': [o for o in traced if o['where'] == 'brief'],
 'more_spread_over_the_report': [o for o in traced if o['where'] not in ('page', 'brief')],
 'cells_held_by_script_besides': {
   'section C, the 14 tables of differences and the 10 tables of rows, against making_1.json': 1464,
   'the words and the guard tables, against making_1.json and trained_out.json': 402,
   'Annex 3, 32 tables of runs (3.1 to 3.5, 3.8 to 3.12, 3.15), against scores.json -> runs -> run -> set -> main or own_family': 2940,
   'the 36 numbers of the check C2 (c), against gate.json': 36,
   'apart': 0},
 'rounding': "For all 92 lines of differences the numbers as printed give the same outcome of 'counts at +m', 'counts at -m' and 'stays at or below b' as the numbers of the file, and no printed d_i, mean or mean plus twice the standard deviation lies on another side of an edge than in the file (report/check/check_rounding.py). No ratio of the guard is rounded across the line: six decimals, the nearest is 0.950522.",
 'that_did_not_trace': [every_trained],
 'not_numbers_of_a_frozen_file_and_said_so': "The ratios of seeds 1 and 2 (D.1) are computed from records that the freeze names; the times of the trainings (B) are counted from queue.log; the numbers of the third hand are those of report/third.json; who saw what and when is told as the coordinator's account.",
}

fix = {
 'entries_in_fix_md': 54, 'findings': 53, 'changed': 51, 'changed_in_part': 1, 'not_changed': 1, 'the_third_hand_changed_and_counted_apart': 1,
 'every_finding_of_the_two_lists_has_an_entry': "claims 1 to 14; missing 1.1 to 1.7, 2.1, 2.2, 3.1 to 3.7, 4.4, 4.5, 4.6, 4.7, 4.11, 4.12, 5.1, 5.3, 5.4, 5.5, 6.1 (six), 6.2 (two), 6.3, 7.1 to 7.4: 14 and 39.",
 'new_sentences_found_in_the_built_files': "101 quoted pieces of the entries 'New' of fix.md, all found in report.md or on the page (report/check/check_fix.py, a script of my own).",
 'old_wordings_searched': "'before any test eye was read', 'read for the first time', 'the test eyes were first read', 'before any network was trained', 'no word at all', 'has no word' (of a row), 'prints no outcome of a test', 'within 0.0005 of the line', 'could not answer', '5.3 %', 'measured how long', 'the texts are silent' (on the page), 'does not hold in this run', 'Nobody opened a score' (as a fact of the files), 'agreed on every score' (without 'that a test reads'), 'ratio less line' (for seeds 1 and 2): none is left but inside a quoted older sentence with what it means beside it (F, item 28; G, the head of the list).",
 'changed_as_said': True,
 'changed_in_part': {'finding': 'missing 6.3', 'what_is_not_changed': 'the brief does not say in words how sharp each test was', 'reason': "A29, point 4, turns the paragraphs that told it into pointers to the column, and the reader had left the question to the coordinator; no ruling gives the leave.", 'borne_out': True},
 'not_changed': {'finding': 'missing 7.3 (with 4.10)', 'reason': "A29, point 8: 'of a rule's number outside a gate of R2 it gives the number in its table and no sentence'; the purpose of Annex 3.13 stands in limit 14, which quotes the protocol's sentence whole.", 'borne_out': True, 'held': "Annex 3.13 gives rule1_L.all 0.3096 and 2.9655 and rule4_L.all 0.0675, 0.002215 and 1.0333 in its table (scores.json -> rules -> main); no sentence of the report says which lies outside a gate."},
 'a_finding_that_changes_what_a_reader_takes_away_and_was_not_changed': 'none: claims 1 to 5 and missing 1.1 to 1.7 are all changed',
}

disclosures = {'items_in_DISCLOSURES_md': 30, 'items_in_section_F_of_the_report': 30, 'each_once': True, 'missing': [],
 'order_in_the_report': [30, 29, 1, 5, 9, 12, 13, 15, 28, 24, 25, 19, 22, 20, 23, 21, 17, 18, 11, 3, 27, 4, 8, 14, 16, 6, 7, 26, 2, 10],
 'note': "The order by gravity is the report's and is said to be. Several items run to more than two sentences (1, 12, 22, 24, 28, 29, 30): the clauses were added at the readers' asking and, for item 1, because addendum 2, section 7, names the sentences that the report says."}

page = {
 'words': 250, 'the_same_bytes_as_its_source_build_owner_for_the_owner_md': True,
 'sentence_by_sentence': [
  {'sentence': "Stage S did not answer its questions. All seven rows have one word: `not decided: not trained out`. No pass, no fail.", 'true_by_the_files': True, 'file': 'harness/runs/makings/making_1.json -> row -> word'},
  {'sentence': "A guard, fixed before any training: a network that is still learning is not held against another; the gap might only show how far each has come.", 'true_by_the_files': True, 'file': "protocol, 4.2 (fixed 02:23 UTC on 5 December; protocol/protocol.sha256)"},
  {'sentence': "'Still learning' means: a new training from its first step, with twice the steps, its schedule stretched and other windows, ended with a loss over 5 % lower.", 'true_by_the_files': True, 'file': "protocol, 4.2 and 12.6; addendum 2, 1.6; trained_out.json -> line 0.95; records R_s0, R_s0_4000, R_s0_8000 -> steps, generator_seed"},
  {'sentence': "The main network, which every question reads, ended 5.26 % lower, from 2,000 steps and 4,000.", 'true_by_the_files': True, 'file': "trained_out.json -> at_2000 -> R -> ratio 0.9473983504001829 (5.2602 %); at_4000 -> R -> ratio 0.9474119908786526 (5.2588 %); making_1.json -> row -> trained_out holds R in all seven rows"},
  {'sentence': "How many steps suffice is not known.", 'true_by_the_files': True, 'file': 'no file holds it; trained_out.json ends at the twins of 8,000 steps'},
  {'sentence': "The queue ran to its end as fixed, nothing cut.", 'true_by_the_files': True, 'file': "harness/runs/QUEUE_ENDED; queue.log, last line; test_eyes_begun.json -> cut 0; queue_start.json -> budget_stood false"},
  {'sentence': "Two scorers agreed on every score that a test reads; all is frozen.", 'true_by_the_files': True, 'file': "freeze.json -> two_scorers (23,748 numbers, largest difference 5.551115123125783e-17, disagreements 0, no directory without a second score); freeze.json -> files (1,798)"},
  {'sentence': "The rule for the words was fixed before the queue's first job on the test eyes.", 'true_by_the_files': True, 'file': "harness/reading.sha256 (written 2026-12-05T21:05:08Z); test_eyes_begun.json -> written 2026-12-06T02:09:14Z, reading_sha256"},
  {'sentence': "Both test eyes are no longer unseen: the queue scored every trained network on them once; the scores are printed.", 'true_by_the_files': "in all but two words: 'every trained network' is 42 of the 50 trained networks", 'file': "scores.json -> runs (42); freeze.json -> files (50 weights.pt); report_printed_0248.txt"},
  {'sentence': "(A trial read one scan before any training.)", 'true_by_the_files': True, 'file': "DISCLOSURES.md, items 1 and 12; addendum 2, section 7 and 6.7"},
  {'sentence': "The texts name no further training.", 'true_by_the_files': True, 'file': "protocol, 4.2 ('once') and section 6, step 7b; section 5 ('No third round.')"},
  {'sentence': "The truth volume is written; the stack as built, never.", 'true_by_the_files': "by the text's sentence of defaults (protocol, section 5: 'the truth is written now ... the stack as built never'); as a fact that a truth volume stands, no file of this experiment shows it, and the brief says 'is written in any case'", 'file': 'protocol, section 5, its last paragraph'},
  {'sentence': "A volume with random physics and a signal volume are not earned: both need a pass of S2.", 'true_by_the_files': True, 'file': "protocol, section 5, the table, rows S1 ('if S2 passes', twice) and S2 ('Pass: a volume with random physics may be written.'); making_1.json -> S2 -> word"},
  {'sentence': "On real volumes the texts read two ways; the coordinator rules for the harder until the owner decides: nothing starts on these weights.", 'true_by_the_files': True, 'file': 'COORDINATOR.md, amendment A29, point 3'},
  {'sentence': "Simulated volumes, assumed depth physics, eight prototype eyes. Nothing about real volumes.", 'true_by_the_files': True, 'file': "protocol, its head and section 1"},
 ],
 'the_limit_is_in_it': True,
}

prose = {
 'a_sentence_that_compares_two_arms_or_an_arm_and_a_rule_as_a_finding_a_trend_or_a_hint': 'none, in the report, on the page, in a heading, in a caption or in the figure',
 'how_it_was_read': "Every line of the report that is no table line (599 lines of prose, with the headings and the sentences above the tables) was read once for this alone, and the page; then both were searched for 65 words and phrases that could carry a comparison (better, worse, ahead, beat, higher, suggest, trend, hint, as expected, would have, pattern, probably, favours, best, gap, finds more, shows that, evidence and others: report/check/comparative_words.txt and comparative_words_2.txt). Every hit is the question of a row, a quotation of a fixed text, the description of a test, or a sentence about an arm and the line of the guard.",
 'looked_at_closely_and_found_to_be_none': [
   "THE GUARD, 'How near each arm lies to the line': each arm beside the line 0.95, and 'Z at 4,000 steps is the nearest of all 14 ratios'. These hold a ratio against the line, which the order for the report asks; no arm is held against another in a score.",
   "The sentence 'the rows do not have one sign' in the words of S1, S3 and S4: it is the sentence rows_disagree_in_sign of making 1 in the protocol's words, and the report says that it reads nothing from it.",
   "C, 'How to read this section': 'So an empty cell (null) in that column shows that the difference counted at its margin', with 'Under the guard this is no word and no finding' behind it. This is the one plain sentence that A29, point 4, asks.",
   "D.9: 'whether five of the 62 differences are decided for the call of seeds 3 and 4'. It is a count of an outcome of a test, names no difference and gives no direction; the mender left it to the coordinator (fix.md, 'For the coordinator', point 7).",
   "Rows S4-K and S5: 'So in this run a difference may be how far each has come.' A caution, no reading.",
 ],
 'tables': "No table is ordered by a score: the arms stand in the order of trained_out.json throughout. The figure holds the 14 ratios of the training side in that order, the line, and no score.",
 'other_things_a_report_of_this_experiment_must_never_do': "No word that the reading did not give; neither 'anatomy' (six lines: keys of the gate, the heading of its table, quotations, the denial) nor 'the eye model' (one line, the denial) of R beside N; arm N is 'tubes with 10.6 % more class voxels than the eyes'; nothing is claimed about real OCTA, a clinical device or pre-training on real data; no score, sum or ranking is added; no word on how the work was organised (searched: agent, workflow, the names of AI products).",
}

rulings = [
 {'point': 1, 'ruling': 'how the reads of the test eyes are told', 'met_in_the_report': True, 'met_on_the_page': True,
  'to_the_letter': "In the report yes: 'the reading was fixed (21:05 on 5 December) before the queue's first job on the test eyes ... and the queue scored every trained network on the test eyes once' (F, item 28), 'Fixed before the queue's first job on the test eyes' (D.9), 'a trial of the scoring code had read one scan of test eye 6007' before any training (D.6; 'the scoring code' is the word of addendum 2, section 7). On the page the second clause is to the letter; the first reads 'The rule for the words was fixed before the queue's first job on the test eyes' ('the rule for the words' for 'the reading'), and the third is cut to '(A trial read one scan before any training.)', without 'of the harness's code' and 'of test eye 6007'. Neither 'before any test eye was read' nor a bare 'read once' is left in either file.",
  'note': "The words that the ruling gives, 'every trained network', do not hold to the letter by the files (42 of 50): see the point left."},
 {'point': 2, 'ruling': 'a signal volume is not earned', 'met_in_the_report': True, 'met_on_the_page': True,
  'to_the_letter': "The page: 'A volume with random physics and a signal volume are not earned: both need a pass of S2.' It never says 'the texts are silent'. H.3 says both places (the table's 'if S2 passes'; the sentence of defaults, and that the fixed texts do not say whether the guard's word counts as 'has not failed') and 'Which of the two places is to hold in a later experiment is the owner's to say.'"},
 {'point': 3, 'ruling': 'stage R', 'met_in_the_report': True, 'met_on_the_page': True,
  'to_the_letter': "H.6 tells what the texts fix, the three cases of entry 6 in the texts' words, the weights named for R0 alone, the line of R3, the two readings, that the tie rule is worded for the reading of section 5, and the ruling as the coordinator's and no fixed text, quoted: 'until the owner decides otherwise the harder reading holds, and no stage R is started on the weights of 3D-1'. The page: 'On real volumes the texts read two ways; the coordinator rules for the harder until the owner decides: nothing starts on these weights.'"},
 {'point': 4, 'ruling': "'caught nine times in ten'", 'met_in_the_report': True, 'met_on_the_page': 'the ruling asks nothing of the page',
  'to_the_letter': "The column stays in all 14 tables of differences. One plain sentence says what an empty cell is, and 'Under the guard this is no word and no finding: a difference of an arm that is not trained out may count only because one side has come further.' 'It prints no outcome of a test' is gone; the report says 'It gives no word of a test'. The six paragraphs 'How sharp the test was' are pointers to the column; place 6 of G points to C."},
 {'point': 5, 'ruling': 'the ratios of seeds 1 and 2', 'met_in_the_report': True, 'met_on_the_page': 'the ruling asks nothing of the page',
  'to_the_letter': "D.1, under the head 'Beside the guard, and read by no rule: how far a ratio moves from one training to the next'; 0.005 to 0.033 (computed again here from the 36 records: right); 'The report draws nothing from these numbers'; 'At 4,000 steps there is one twin of 8,000 steps an arm, so no such spread can be given there'. The column 'ratio less line' for these seeds was taken out by the mender; the ruling does not speak of it."},
 {'point': 6, 'ruling': 'items 29 and 30 of the disclosures', 'met_in_the_report': True, 'met_on_the_page': 'the ruling asks nothing of the page',
  'to_the_letter': "Item 29: F and D.9. Item 30: F, THE GUARD ('One thing the text says shortly, and every word rests on it'), G ('Two short places of the texts are not in this list') and limit 12."},
 {'point': 7, 'ruling': 'what a twin is', 'met_in_the_report': True, 'met_on_the_page': True,
  'to_the_letter': "THE GUARD, 'What a twin is'; the brief in one clause, with 'How many steps would be enough is not known; the guard did not measure it.' The page has the clause ('a new training from its first step, with twice the steps, its schedule stretched and other windows, ended with a loss over 5 % lower') and 'How many steps suffice is not known.'; 'the guard did not measure it' is not on the page."},
 {'point': 8, 'ruling': 'smaller points', 'met_in_the_report': True, 'met_on_the_page': 'the ruling asks nothing of the page',
  'to_the_letter': "C names the keys of making 1 that it leaves out, without a value (every key of extra and of a difference in making 1 is either told or named there); of a rule's number outside a gate of R2 the report gives the number in the table of Annex 3.13 and no sentence; items 6 and 7 are told with addendum 2, section 5, 'at 08:56'; A28, point 5, is quoted in D.6."},
]

points_left = [
 "THE PAGE, 'Spent', AND FOUR PLACES OF THE REPORT: 'the queue scored every trained network on them once'. By the files 42 of the 50 trained networks were scored on the test eyes (scores.json -> runs: 42; freeze.json -> files: 50 weights.pt; queue.log: 50 trainings, 42 jobs 'test eyes' of a run). The eight without scores are the twins that only the guard reads (R0_s0_4000, 2D-P_s0_4000 and the six twins of 8,000 steps), and the report says of them itself that they have no scores (B; THE GUARD; H.4). The same words stand in the brief, in D.6 (its head, and 'Every run was scored on eyes 6007 and 6008 once'), in F, item 28, and in H.5. They are the words of A29, point 1, and of item 28 of DISCLOSURES.md, so the mend is the coordinator's: either other words (for the page, with the same number of words: 'the queue scored 42 trained networks on them once'; in the report: 'every run that has scores, 42 of the 50 trained networks') or a written line that 'trained network' means the 42 runs with scores. What a reader takes away, that both test eyes are spent, does not change.",
]

for_the_coordinator = [
 "The one point left is in words that A29, point 1, gives to the letter ('the queue scored every trained network on them once'); the mender could not change them without a ruling, and neither can a checker. Item 28 of DISCLOSURES.md holds the same words; items are not rewritten, so a mend there is a new item.",
 "The page stands at exactly 250 words, and its build refuses more: a mend on the page has to keep the count. 'every trained network' against '42 trained networks' keeps it.",
 "A29, point 1, on the page: two of its three clauses are shortened ('The rule for the words' for 'the reading'; '(A trial read one scan before any training.)' without 'of the harness's code' and 'of test eye 6007'). I counted the point as met, because every fact of the ruling is on the page and neither forbidden wording is; if the coordinator holds the page to the letter of all three clauses, this is a second point, and by the rule of this check the verdict would then be 'not yet'.",
 "A29, point 7, on the page: 'the guard did not measure it' is not there (the brief and THE GUARD have it); the page says 'How many steps suffice is not known.' Counted as met.",
 "The page says 'The truth volume is written'; the brief says 'is written in any case', the protocol 'the truth is written now'. Someone who repeats the page may take it as a fact that a truth volume stands. No file of this experiment shows one; the sentence is the text's default and holds as such.",
 "The nine points that the mender left for the coordinator stand in report/fix.md and are not decided: among them that the column 'ratio less line' of seeds 1 and 2 was taken out though A29, point 5, does not speak of it; that the brief does not say in words how sharp a test was; and that D.9 tells 'five of the 62 differences' (a count of an outcome of a test, no direction).",
 "D.1 prints the ratios of seeds 1 and 2 with six decimals, as A29, point 5, rules. A reader can see from them on which side of 0.95 another seed lies (the column for it is gone, the numbers are not). The report draws nothing from it and says so.",
 "Working files in the report's folder still hold the wordings that were taken out: report/tables/tables.md (lines 1701, 1758 and 1759: 'before any test eye was read', 'the test eyes were first read'), report/write.json (under 'summary_for_the_owner' the page of before the fix: 'could not answer', '5.3 %', 'read once', 'the texts are silent') and report/before_the_fix/. What goes to the owner is report.md with figures/guard_trained_out.png and summary_for_the_owner.md, and nothing else of the folder.",
 "Section F tells several items in more than the one or two sentences that the order for the report names (items 1, 12, 22, 24, 28, 29, 30). The clauses were added at the readers' asking, and for item 1 addendum 2, section 7, names the sentences. Nothing is hidden by it; whether it is shortened is the coordinator's choice.",
 "The sentence read_at_4000_steps is told in the report's own words in each row; the passage of the protocol that it stands for (4.2) is quoted once, in THE GUARD.",
]

not_checked = [
 "Annex 3.6 (the floors beside P), 3.7 (the rate e), 3.13 (the numbers of R2, but for four cells) and 3.14 (per eye), Annex 4, 5, 6.2 to 6.7 and 7 were not held cell by cell here beyond the numbers listed; the report's own check (report/tables/checks.json: 13,567 entries against their files, none apart) was read and not run again.",
 "The 64 places of section G were counted (64, numbered 1 to 64) and read, not held one by one against reading/SILENCES.md.",
 "All 243 quotations were found word for word in a text by a script; the section that the report names for a passage was looked up for 35 of them, not for all.",
 "report.md was not built again from report/build/parts (no script of another step was run); the page was held against its source and is the same bytes.",
 "Who saw which word of the guard when, and that nobody opened a score while the queue ran, cannot be checked from files; the report tells both as the coordinator's account.",
 "The numbers of the third hand (7,932; 310; 0.0) were read in report/third.json and not computed again; the loss on the 64 fixed windows was not computed again.",
 "report/met.md and report/obligations.md were not held against the report.",
 "No file of the test eyes, no output of a trial, no real data and no closed folder was opened. No Python file of reading/a, reading/b, reading/records or protocol/ was run, and none of evaluate.py, rules.py, run_queue.py, freeze.py and print_scores.py. Only scripts of my own under report/check ran, and they read.",
 "How a browser renders the long table cells and the figure was not looked at; the figure was looked at as a picture.",
]

result = {
 'what': "The last check of the report of stage S of experiment 3D-1 before it goes to the owner. The checker wrote none of the report and changed none of it.",
 'written': now, 'result_file': BASE + '/report/check.json',
 'verdict': verdict, 'in_three_sentences': three,
 'read': ["report/NOTE_FROM_THE_COORDINATOR_0339.md, _0445.md, _0517.md (first)", "report/report.md (2,499 lines, built 05:45 UTC): every line of prose; its tables by script", "report/summary_for_the_owner.md", "report/fix.md, report/attack_claims/for_the_writer.md, report/attack_missing/for_the_writer.md", "COORDINATOR.md, amendments A28 and A29; the times of the points of A26", "DISCLOSURES.md, whole (30 items)", "reading/records/FORMAT.md, 2.5 and 2.9 to 2.11; reading/SILENCES.md (its places counted)", "protocol/protocol.md, section 5; the places of 35 quoted passages in the three fixed texts", "harness/runs: trained_out.json, makings/making_1.json and making_2.json, freeze.json, scores.json, test_eyes_begun.json, queue_start.json, QUEUE_ENDED, queue.log, scorers_on_the_threshold_fields.json, rules_against_the_scorers.json, rules/rules.json, 40 records of trainings (keys that are no score)", "gate/gate.json (steps 7, 8 and 9), harness/README.md (the paragraphs on print_scores.py), harness/reading.sha256, followup/hold_after_printing/hold.json, report/third.json, report/tables/checks.json, report_printed_0248.started and .txt (its lines counted)"],
 '1_the_words': words, '2_numbers': numbers, '3_the_fix': fix, '4_disclosures': disclosures, '5_the_page_for_the_owner': page, '6_the_word_against_the_prose': prose, '7_the_rulings_of_A29': rulings,
 'numbers_traced': len(traced), 'numbers_that_did_not_trace': [every_trained],
 'words_held_against_the_making': words['held'] + ' ' + words['on_the_page'] + ' ' + words['sentence_names'],
 'points_left': points_left, 'for_the_coordinator': for_the_coordinator, 'not_checked': not_checked,
 'refused_by_a_safeguard': "Nothing was refused. No tool and no safeguard stopped a step of this check.",
 'scripts_of_this_check': sorted(f for f in os.listdir(BASE + '/report/check') if f.endswith('.py')),
 'disk': 'free space was 10,158 MB when the check began (bound 8,300 MB); report/check holds under 1 MB',
}
json.dump(result, open(BASE + '/report/check.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False, default=str)
print('written', now, os.path.getsize(BASE + '/report/check.json'), 'bytes; traced', len(traced), by_place)
