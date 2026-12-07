"""The words of the result of round 5 of the comparison: what was read and decided by the
one who compared, as against what the tools of this folder counted (``write_result.py``
gathers both into ``../round5.json``)."""

from __future__ import annotations

from typing import Any

IN_THREE_SENTENCES = (
    "On the 115 made-up cases of the records (the 110 that stood and five that this round "
    "added, each made anew by make_records.py) the two makings agree in every name and "
    "number and both give every answer by construction, and both do what point 24 of A26 "
    "decides: the name of a best rule is one of the seven words rule1 to rule7, the helper "
    "is taken only if a def of that name in the helper's file made it, and a helper that "
    "ends the process ends the making with its exit code and without a reading. 96 of 97 "
    "faults planted in each making are noticed by a made-up case and the one left in each "
    "('a d_i of exactly 0 counts') cannot change any output; eight faults in each were "
    "noticed by none of the 110 cases that stood, four of them of a kind that a record of "
    "the queue can show (rule1, rule2, rule4 or rule5 left out of the seven words), and the "
    "five new cases notice all eight. No finding is left for either making: the one place "
    "where the two part (a file in the helper's place that gives its function only through "
    "a __getattr__) is decided by no text and reached by no record of the queue and no run "
    "under the harness, so by point 24 (d) it is listed for the report and the makings stay "
    "as they are; the records, which changed in this round (115 cases, 50 silences, point "
    "24 in their words), are to be given their digests as they stand now."
)

DONE = (
    "By A26, point 24 (d): the two agree in every name and number on every case of the "
    "records (115); both give every answer by construction; every planted fault that can "
    "change an output is noticed by a case (96 of 97 in each, and the one left can change "
    "none); both do what the points of the amendment decide (held by the cases, by "
    "check_form.json, by helper_states.json for points 19 (d), 21 (c), 22 (c), 23 and 24 "
    "(b) and (c), and by reading both). Neither making was changed by this round, and "
    "neither has a point on its list."
)

MADE_ANEW = (
    "Every case was made anew by reading/records/make_records.py in this round. The 110 "
    "that stood were made and their texts held, file by file, against the bundles that "
    "rounds 2 to 4 kept: the same. make_records.py gained its one key while that ran, so "
    "the digest of every one of the 115 cases was computed again with the file as it "
    "stands (make_records.py --digests): the 110 have the digests they had. The makings "
    "were run from copies in compare/round5/a and compare/round5/b, loaded in one process, "
    "on the texts of each case (tools.Stand); beside that as the harness runs a making, "
    "on 25 cases from the copies and on 3 from their own places (at_their_place.json)."
)

THE_HELPER = (
    "protocol/power_of_the_rule.py is called as it stands and never copied. In run_all.py "
    "and faults.py each distinct (spread, margin, n) is asked once, and what the frozen "
    "helper gave for it in rounds 1 to 4 is kept "
    "(caught_nine_in_ten_of_rounds_1_to_4.json); no (spread, margin, n) was asked in this "
    "round that the kept file does not hold. helper_again.py called the frozen helper anew "
    "for every (spread, margin, n) that the makings ask on the 115 cases and held the "
    "numbers against the kept ones. As the harness runs a making (as_the_harness.py, "
    "at_their_place.py) each making loads the helper itself from its place."
)

WHICH_IS_RIGHT = (
    "The two differ on no case, and neither differs from an answer by construction on any "
    "case. Nothing was to be decided between a making and an answer in this round."
)

AS_THE_HARNESS = (
    "as_the_harness.py runs each copy as print_scores.run_making builds the command: "
    "/opt/vev/bin/python -B <file> --runs <a made-up runs directory, made anew> --out <a "
    "file>, a process of its own started in the folder of the file, nice 15, two threads. "
    "Held: exit code 0; what was written is what the making gives in memory, by the rule of "
    "the harness; every file of the runs directory has the bytes it had; one file was "
    "made. The copies lie in compare/round5/a and b, from where ../../../protocol is the "
    "frozen helper's folder as it is from reading/a and reading/b. print_scores.py itself "
    "was not run."
)

AT_THEIR_PLACE = (
    "at_their_place.py runs reading/a/read.py and reading/b/read.py themselves, each "
    "started in its own folder as the harness starts a making, on three made-up runs "
    "directories made anew. From there the helper is reached as the harness will have it "
    "(three_d/exp1/protocol), not through compare/protocol as from the copies. Held: exit "
    "code 0, the answer by construction, the two against each other, that every file "
    "under reading/a, reading/b and reading/records has the bytes it had (COORDINATOR.md, "
    "A25, point 2, asks this of the stage that fixes the reading; this is a first look), "
    "and that nothing was written beside the frozen helper."
)

HELPER_STATES = (
    "helper_states.py puts a copy of each making where ../../protocol/power_of_the_rule.py "
    "is a file of the script (41 states: the 27 of round 4 and 14 for point 24 (b) and "
    "(c)) and runs it as the harness would, on the base case. The frozen helper is not "
    "touched. Held: the exit code, whether a reading was written, whether the two readings "
    "are the same by the rule of the harness."
)

HELPER_FAULTS = (
    "No made-up record can notice a fault where a making loads the helper. Seven such "
    "faults were planted in a copy of each making (a name that is no function taken; an "
    "end of the process while the file is loaded not held back; the helper not loaded "
    "where no row can be read; whatever can be called taken; every function of Python "
    "taken; the name of the def not asked; the file of the def not asked), and each copy "
    "was run as the harness runs a making from a place where the file that shows the fault "
    "stands for the helper. A fault is noticed when the copy ends otherwise than the making "
    "as it stands."
)

NAMES = (
    "names.py: the base case with the best rule of L.all written as another word and an "
    "entry under the key that the word makes (the numbers of rule7_L.all), 28 words; both "
    "makings in memory. Held: which words either making reads, and whether the two differ."
)

READ_AGAINST_THE_TEXTS = [
    "Both makings were read whole in this round (a/read.py 1,506 lines, b/read.py 1,447 "
    "lines) by a reader who wrote neither, against section 5 of the protocol whole (the "
    "three words, where the margins come from, seeds 3 and 4, what a 'no' is worth, the "
    "three guards, the table and what follows it), 4.2 (thresholds, arm N, trained out), "
    "section 6 (the queue, the cuts); addendum 1, A.9, A.10, A.13, A.15, section C, E.4 "
    "and E.6; addendum 2, the head (the tie rule), 1.5, 2, 3, 4 and 6.3; A26 whole (its 24 "
    "points); FORMAT.md whole. Each was also held against its copy of round 4, line by "
    "line.",
    "The three words: 'counts' asks every d_i above 0, the mean above m and the mean above "
    "twice the standard deviation, each strictly, in both; 'counts at -m' turns the signs; "
    "'stays' is loose (every d_i at or below b, the mean plus twice the standard deviation "
    "at or below b); 'within' reads 'between -b and +b' without the ends and the size as "
    "the size of the mean plus twice the standard deviation, at or below b, with the other "
    "readings under two_readings for S4 alone; 'not decided' is anything else. The standard "
    "deviation has n - 1 in both. Every test is decided on exact fractions of the decimal "
    "numbers that the record holds; no square root enters a test.",
    "Seeds 3 and 4: called where the row (or a half of S4-K) is 'not decided' on three "
    "seeds and a difference of its own that calls is not decided with 4 * variance above "
    "the square of its margin (addendum 1, A.15, point 3); for all arms of the row "
    "(addendum 2, section 4, point 4: S1 R and H; S2 H and R; S3 R, Z and X; S4 R and N; "
    "S4-K R, N and 2D-V; S5 R and 2D-V); none for S2x, for the rate e, for the differences "
    "against 2D-P and of H against a best rule, for a score of S2 without a ceiling, after "
    "a cut of an arm (whole, or its seeds 1 and 2), under the guard, or where the row "
    "fails by the other reading of a place; five seeds only from runs of step 11 at the "
    "steps of the row; the call is asked of three seeds alone, so there is no third round; "
    "on five d_i the same tests; a word decided on three seeds stands and five-seed numbers "
    "stand beside. The same in both.",
    "What a 'no' is worth: caught_nine_in_ten(sd, m, n) of the frozen helper beside every "
    "difference that does not count and has three d_i on three seeds or five on five, "
    "called with the standard deviation as it is written; null elsewhere and where the "
    "helper's number is not finite. The same in both.",
    "The three guards: (1) 'trained out: not checked' first (an arm without an entry or "
    "with another word), then 'not decided: not trained out' at 4,000 steps; under either "
    "no key of the row holds a word of the reading (A26, points 14, 18, 20). (2) The "
    "largest vessel: every test on K2 asks both forms (the wiring and the depth half of "
    "S4-K, K2 in the pass of S5 and, by the harder reading, in its fail). (3) The rows: S1 "
    "asks the capillary rows of L and of U to count for a pass; beside every difference in "
    "L.all and U.all stand the rows wide and capillary with their recall and whether a row "
    "disagrees in sign. The same in both.",
    "The table, cell by cell: S1 (all four at +0.05, the capillary rows among them; the "
    "fail in the row 'all' of L or of U at +0.02 with H counting there at +0.05; 'nothing "
    "to learn' where the row stays and H does not count), S2 (both stay at or below 0.05 "
    "with H a ceiling in both; either counts where H is a ceiling; 'not read: H is no "
    "ceiling' by score), S2x (no word; either counts at +0.05; both within 0.02), S3 "
    "(addendum 1, A.9: R less Z and X less Z count at +0.05 in that one score; the fail on "
    "R less Z in L and in U without X; X cut; the rate e at +0 on the L marks in every "
    "case and on the U marks where the pass was earned in U), S4 (either counts at +0.02; "
    "both within 0.02; N with its own thresholds, those of eye 6006 beside), S4-K (wiring "
    "at +0.05 and at or below +0.02, depth against 2D-V at +0.02 and -0.02, every test in "
    "both forms of K2), S5 (at least one of the four counts at +0.02, K2 in both forms; "
    "every one of the four stays at or below +0.02). The same in both, and as the texts "
    "have it.",
    "The sentences: both name the 55 sentences of FORMAT 2.9 in its order, and every one "
    "is said in some case (check_form.json). Whether a sentence applies is in no answer "
    "(A26, point 21 (d)); it was held by reading both against FORMAT 2.9 and by the two "
    "agreeing in every name on all 115 cases.",
    "A cut and 'not trained out': an arm that a cut took whole is no arm of the row and "
    "its differences have no seeds; from cut 5 S3 and from cut 6 S4 and the wiring half of "
    "S4-K are 'not decided' whatever runs stand and call no seeds (A26, point 13); a row "
    "with an arm that is not trained out at 2,000 steps is read at 4,000 steps, every arm "
    "of it, with the numbers of 2,000 steps beside. The same in both.",
    "What changed since round 4 (each making held against its copy of round 4): in both, "
    "the name of a best rule (the seven words in the place of a pattern) and the check of "
    "what stands under the helper's name (a function of Python whose code has the name "
    "caught_nine_in_ten and was made from the helper's file). No other line of either "
    "changed but comments.",
    "What a making does that no sentence asks: nothing was found in either. Two places "
    "where the code of the two differs and no record of the queue can show it: how the "
    "name of the helper is looked up (part 1 of compare/round5/SILENCES.md), and what S1 "
    "would write under extra.best_rule for a word that is none of the seven (one writes "
    "null, one the text as the record has it); the second can show in no output at all, "
    "because S1 is read only where all four best rules are among the seven words.",
]

FINDINGS_FOR_A: list[Any] = []
FINDINGS_FOR_B: list[Any] = []

FINDINGS_ON_THE_RECORDS = [
    "The words of the records lagged behind A26: FORMAT.md, 1.3 and 2.1, had the form 'the "
    "word rule and digits' and 'a name that can be called and is no function', and "
    "SILENCES.md said 'NOT DECIDED BY A26' in places 44 to 47 and took in place 45 the "
    "reading that point 24 (a) turned. Both makers had named this. Brought in: FORMAT.md "
    "(head, 1.3, 2.1, 2.11), SILENCES.md (head, places 42 and 44 to 47), CHANGED_BY_A26.md "
    "(part 9). One rule of the format changes, for records that the queue cannot write: "
    "rule0, rule8, rule10 and every other word that is none of the seven name no best "
    "rule.",
    "No case named rule1, rule2, rule4 or rule5 as a best rule, though the queue can write "
    "such a record (rules.best_rule may choose any of the seven). A making that left one "
    "of these four out of its seven words gave the answer of every one of the 110 cases: "
    "four planted faults in each making were noticed by none. Added: the case "
    "best_rules_are_four_other_rules with its answer (S1 'not decided', S2 'pass', "
    "S1.best_rule names the four), and in make_records.py the key best_rule_in_the_search, "
    "which names another of the seven rules as the best of the search, as rules.best_rule "
    "would. Maker A had named this lack in its result of round 4.",
    "No case named a word of the form 'rule and a number' that is none of the seven "
    "(rule8, rule10, rule0), and none a rule's word with something before it: four planted "
    "faults in each making were noticed by none of the 110 cases (the form of the making "
    "as it stood before point 24; eight words; the rules counted from 0; the word matched "
    "at its end only). Added: best_rule_is_rule8, best_rule_is_rule10, best_rule_is_rule0 "
    "and best_rule_with_a_blank_before, each with its answer; in three cases and not in "
    "one, so that a making that took one of the words and not the others is noticed. Both makers had named the lack of rule0, rule8 and rule10 in their results of round 4.",
    "Three places that A26 does not decide were listed (SILENCES.md, 48 to 50): a file that "
    "asks Python for the end of the process while it is loaded; what '(a def)' of point 24 "
    "(b) covers; a name that the helper's file gives only when it is asked. None can be "
    "reached by a record of the queue or a run under the harness; by point 24 (d) none has "
    "a case.",
]

KINDS_OF_FAULTS = (
    "The 84 and 85 of round 4 (comparisons turned loose or strict; 'either' for 'both' and "
    "the reverse; each guard left out; margins and bounds of the neighbouring row; n for n "
    "- 1; once for twice the standard deviation; a fail read off the mean without its "
    "spread; the wrong scorer; the rate e not read; seeds called on a wrong condition; a "
    "cut arm given a word; the capillary row not read; the ties turned to 'fail'; the "
    "points of A26; a best rule without a score or without a name), every one tried anew "
    "on the makings as they stand, nine of them written anew because the makers had "
    "changed the text that they replace (a75, a82, a83, a84; b75, b82 to b85; b83, which "
    "was 'a zero before the number of a rule is taken for its name', is now the form 'rule "
    "and digits' in the place of the seven words), and thirteen more in A and twelve in B "
    "for point 24 (a): the form 'rule and digits' in the place of the seven words (a85); "
    "'rule' and a number without a zero before it, as both makings stood before point 24 "
    "(a86, b86); each of the seven words left out, one at a time (a87 to a93, b87 to b93); "
    "rule8 or rule0 taken for a rule (a94, a95, b94, b95); what stands before and after "
    "the word taken away first (a96, b96); the word matched at its end only (a97, b97). 97 "
    "in each. Beside them, where no made-up record can notice a fault: seven faults in each "
    "making where it loads the helper, tried with another file in the helper's place "
    "(helper_faults.json)."
)

NOT_NOTICED = (
    "a02 and b02, 'a d_i of exactly 0 counts': it cannot change any output "
    "(compare/round5/SILENCES.md, part 5) and is no fault"
)

RECORDS = {
    "added_cases": {
        "best_rules_are_four_other_rules": (
            "the search chose rule1 (L.all), rule2 (L.capillary), rule4 (U.all) and rule5 "
            "(U.capillary), which score 0.60, 0.39, 0.31 and 0.24 on the test eyes: S1 'not "
            "decided' (R less rule1 in L.all is 0.02, 0.03, 0.04; no seeds), S2 'pass'; a "
            "record that the queue can write; for A26, point 24 (a) (each of the seven "
            "words is a name) and for the planted faults a87, a88, a90, a91 and b87, b88, "
            "b90, b91, which no case that stood noticed"
        ),
        "best_rule_is_rule8": (
            "rules/rules.json names rule8 as the best rule of L.all, with an entry "
            "rule8_L.all: S1 and S2 cannot be read; for point 24 (a) and the faults a86, "
            "a94, b86, b94"
        ),
        "best_rule_is_rule10": (
            "rule10 as the best rule of U.capillary, with an entry: S1 cannot be read, S2 "
            "is read; for point 24 (a) and the faults a86 and b86"
        ),
        "best_rule_is_rule0": (
            "rule0 as the best rule of U.all, with an entry: S1 and S2 cannot be read; for "
            "point 24 (a) and the faults a86, a95, b86, b95"
        ),
        "best_rule_with_a_blank_before": (
            "rule6 with a blank before it as the best rule of L.capillary, with an entry: "
            "S1 cannot be read, S2 is read; for point 24 (a) ('not a word with anything "
            "before or after it') and the faults a97 and b97"
        ),
    },
    "changed_files": {
        "records/make_records.py": (
            "one key more that a case may plant, best_rule_in_the_search (another of the "
            "seven rules is the best of the search, as rules.best_rule would name it); the "
            "110 cases that stood have the digests they had"
        ),
        "records/write_cases.py, cases.json, digests_of_the_cases.json": (
            "five cases after the 110; the 110 that stood have the digests they had"
        ),
        "records/answers/work.py, WORKED.md, <case>.json": (
            "five answers with their reasons, five lines more in the head of WORKED.md; "
            "every answer that stood has the bytes it had"
        ),
        "records/FORMAT.md": (
            "the head, 1.3, 2.1, 2.11: point 24 of A26 (seven words; a def of the helper's "
            "file; the helper's exit code), and the place that it leaves open in 2.1 "
            "(SILENCES 48)"
        ),
        "records/SILENCES.md": (
            "the head; places 42 and 44 to 47 say what point 24 decided; places 48 to 50 "
            "are new (50 places)"
        ),
        "records/test_records.py": (
            "one test more (27): the five new records; the test of the format holds the "
            "new sentences and places 1 to 50"
        ),
        "records/CHANGED_BY_A26.md": "part 9",
        "records/conftest.py": "not changed",
    },
    "kept": (
        "the files that changed, as they stood: "
        "compare/round5/records_as_they_stood.tar.xz; the digests of all 121 files as they "
        "stood: compare/round5/records_as_they_stood.sha256; the digests of all files as "
        "they stand after this round: compare/round5/records_after_this_round.sha256"
    ),
}

SILENCES_WHERE_THE_TWO_DIFFER = [
    "A name that the helper's file gives only when it is asked (records' place 50, new; "
    "compare/round5/SILENCES.md, part 1). The file in the helper's place has no name "
    "caught_nine_in_ten of its own and a __getattr__ that hands out a def of that name of "
    "that file. A asks the file for the name, is given the function and reads with it "
    "(exit code 0, a reading); B looks at what stands in the file under the name, finds "
    "nothing and ends with exit code 1 and no reading. Harder: B's: by A's reading rows "
    "are given their words by a function that does not stand under the name. A26 does not "
    "decide it ('what stands under the name' speaks for B's reading; 'a function of Python "
    "defined in that file (a def)' is true of what A is handed). No record of the queue "
    "and no run under the harness can reach it (the frozen helper is held by its digest "
    "and has a plain def), so by A26, point 24 (d), it is no finding and has no case."
]

SILENCES_WHERE_BOTH_READ_ALIKE = (
    "compare/round5/SILENCES.md, parts 2 to 4. No place is left where both take the same "
    "reading and it is not the harder one: place 45 (rule0, rule8, rule10) was decided by "
    "point 24 (a) the harder way and both follow. Two places that A26 does not decide are "
    "read alike by both (part 3): a file that asks Python for the end of the process while "
    "it is loaded (sys.exit) ends both with exit code 1 and no reading, by points 22 (c) "
    "and 23, though the letter of point 24 (c) would give the file's own code (the tie "
    "rule does not choose: no reading is written either way); and of what '(a def)' of "
    "point 24 (b) covers both take the harder reading (no lambda, no def of another name, "
    "no def from another file or from a text under another file's name; a def within a def "
    "or a class of the file is taken). Everywhere else both take the harder reading or "
    "what A26 decided."
)

FOR_THE_COORDINATOR = [
    "DONE, by the four conditions of A26, point 24 (d). On all 115 cases of the records "
    "the two makings agree in every name and number and both give every answer by "
    "construction; every planted fault that can change an output is noticed by a case; "
    "both do what the points of A26 decide, point 24 (a), (b) and (c) among them. Neither "
    "list has a point. The reading can be fixed by digests: a/read.py 6e0efa65...670cfe97 "
    "and b/read.py f733a3ae...fcc193e9 are the files that were held, and neither was "
    "changed by this round.",
    "THE RECORDS CHANGED IN THIS ROUND, AFTER BOTH MAKERS HAD FINISHED: five cases are new "
    "(115), make_records.py has one key more, FORMAT.md and SILENCES.md hold point 24 (50 "
    "places), the test has one test more, CHANGED_BY_A26.md has part 9. The digests for "
    "harness/reading.sha256 are to be taken of the records as they stand now "
    "(compare/round5/records_after_this_round.sha256 lists them as they stood when this "
    "result was written). The makers have not seen the five new cases; both makings give "
    "their answers.",
    "FOUR OF THE FAULTS THAT NO CASE NOTICED BEFORE THIS ROUND COULD HAVE SHOWN ON A RECORD "
    "OF THE QUEUE: a making without rule1, rule2, rule4 or rule5 among its seven words "
    "read all 110 cases right and would have given S1 (and for rule1 and rule4 also S2) no "
    "word on a real record whose search chose that rule. Neither making has that fault: "
    "both hold all seven words, and the case best_rules_are_four_other_rules shows it.",
    "FOR THE REPORT, as point 24 (c) asks: a helper that ends the process in a call "
    "(sys.exit, os._exit) or at once while its file is loaded (os._exit) ends both makings "
    "with the exit code that it gave, 0 among them, and without a reading "
    "(helper_states.json). Where the file only asks Python for the end while it is loaded "
    "(sys.exit), both makings end with exit code 1: they read points 22 (c) and 23 there "
    "and not the letter of point 24 (c) (records' SILENCES 48). No reading is written "
    "either way, and the frozen helper does neither.",
    "FOR THE REPORT, as point 24 (d) asks: one place where the two makings part and that "
    "no text decides (records' SILENCES 50): a file in the helper's place that gives its "
    "function only through a __getattr__. Making A reads with that function, making B "
    "ends with an error. The harder reading is B's. Under the harness it cannot arise. "
    "Two more places that A26 does not decide are read alike by both (SILENCES 48, 49).",
    "WHAT harness/reading.sha256 HAS TO NAME, as far as this round saw it: reading/a holds "
    "read.py, test_read.py, conftest.py, try_the_cases.py, SILENCES.md and out/ with 110 "
    "files; reading/b holds read.py, test_read.py, SILENCES.md and out/ with 110 files. "
    "The folders out/ are the makers' own tries on the 110 cases that stood before this "
    "round: the five new cases have no file there, and no making reads them. The helper "
    "protocol/power_of_the_rule.py has the SHA-256 f1b6694c...10dc485e and is named there "
    "too (A26, point 15). Both makers' SILENCES.md speak of forty-seven places of the "
    "records; there are fifty now, and by point 24 (d) the makings stay as they are.",
    "WHAT A MAKING TOUCHES (COORDINATOR.md, A25, point 2, asks the stage that fixes the "
    "reading to show it by a test): both makings were run from their own places "
    "(reading/a/read.py, reading/b/read.py), as the harness starts a making, on three "
    "made-up runs directories. Each ended with exit code 0 and gave the answer by "
    "construction; every file under reading/a, reading/b and reading/records had the "
    "bytes it had before; nothing was written beside the frozen helper "
    "(at_their_place.json). As the harness runs a making, from the copies, every file of "
    "25 made-up runs directories had the bytes it had, and each making wrote its one file "
    "(as_the_harness.json).",
    "HOW LONG A MAKING RUNS UNDER THE HARNESS, AND THE HOUR OF print_scores: on the 25 "
    "made-up cases that were run as the harness runs a making the longest run took 46.9 s (most runs 1 to 3 s). The "
    "frozen helper steps by 0.001 from the margin up and passes over 200,000 sets at each "
    "step, so one call costs time in proportion to the spread. Making B's maker wrote down "
    "111 s for one call at a spread of 0.44 on five seeds and under a second below 0.05 "
    "(b/SILENCES.md, part C, place 3); by that, a call costs about 250 s times the spread "
    "on this machine (arithmetic, not timed in this round). A reading has 40 distinct "
    "differences on three seeds, and those that count ask for no number; with every row "
    "read at 4,000 steps and on five seeds it has about 110. So the hour would be reached "
    "at a mean spread of about 0.13 over 110 calls, or 0.36 over 40. With spreads as the "
    "2D harness had them (0.002 to 0.03) a making needs seconds to minutes. The protocol "
    "says that the spread of a 3D training is not known. If it turns out large, a making "
    "may not end within the hour; nothing in a making can shorten the frozen helper, and "
    "print_scores.py --time-limit SECONDS gives a making more time (harness README, "
    "section 9). Not measured on a real record: none was opened.",
    "THE SIZE OF reading/: 25 MB of the 30 MB that the run allows when this was written. "
    "The bundles of the 110 cases that stood are read from compare/round2/bundles, "
    "round3/bundles and round4/bundles and not kept again; compare/round5/bundles holds "
    "the five new ones.",
    "NOT RUN BY THIS ROUND: the makers' own tests (a/test_read.py, b/test_read.py); "
    "print_scores.py, places.reading_refusal and the queue; harness/reading.sha256 was not "
    "written. make_records.py and the records' tests load modules of the harness (freeze, "
    "places, run_queue, rules, scores) to write and hold the layout of a made-up record, "
    "as in every round; no file of the harness was changed and no record, runs directory "
    "or cache of the harness was listed or opened.",
]

NOT_CHECKED = [
    "As the harness runs a making, the copies were run on 25 of the 115 cases (the five "
    "new ones among them), once from a place without the helper and in 41 states of "
    "another file in the helper's place; on all 115 they were run in memory, from the same "
    "copies. The makings in their own places (reading/a, reading/b) were run on three "
    "cases.",
    "Whether a sentence applies is in no answer (A26, point 21 (d)): held by reading both "
    "makings against FORMAT 2.9, by the two agreeing on every case, and by check_form.py "
    "for names and order.",
    "The makers' own tests (a/test_read.py, b/test_read.py) were not run by this round. "
    "Their SILENCES.md were read for the places that changed since round 4 (A: B7 to B13 "
    "and parts 6 to 8; B: B 23, B 24 and part C, places 3 to 5) and not whole; for the 43 places that stood before round 4 this round rests on the "
    "comparison of round 3, whose groups it carries.",
    "print_scores.py, places.reading_refusal and the queue were not run or touched, and "
    "harness/reading.sha256 was not written. Of the files under harness/ this round read lines of rules.py (RULES, how a rule is named, best_rule) and the paragraph of README.md for the two makers of the reading; no record, no runs "
    "directory and no cache was listed or opened.",
    "Outside the records the two makings were held against each other only, with one cheap "
    "number in the place of the helper (outside.py, by_hand.py, names.py); no answer by "
    "construction stands for those records.",
    "Not read again in this round: amendments A15 to A25 of COORDINATOR.md but for point 2 of A25 (read), "
    "harness/DEPARTURES.md, points 56 to 79, section 9 of the harness's README but for "
    "its paragraph for the two makers of the reading (read), protocol 3.6 and 12.7 beyond "
    "what FORMAT.md cites of them, and section 9 of addendum 2 (the "
    "rounds before read them; nothing that this round found rests on them). A26 was read "
    "whole, to the last line of its point 24.",
    "How long a making runs on real spreads (see for_the_coordinator).",
    "mypy was not run; the type hints of what this round wrote were not checked by a tool. "
    "black -l 94 was run on every Python file that this round wrote or changed.",
]

REFUSED = (
    "Nothing was refused by a tool or a safeguard. A guard on the shell's rm stands in "
    "this session; this round ran no rm. The tools of the comparison, as in rounds 2 to 4, "
    "clear the made-up runs directories that they themselves make under "
    "compare/round5/work from within Python; nothing else was removed anywhere."
)

ROUND_2 = (
    "The paragraph of the task on what the first attempt of round 2 left is for the "
    "comparison of round 2 only. This is round 5: of compare/round2, round3 and round4 the "
    "kept bundles were read, the tools of round 4 were read, copied into compare/round5 "
    "and changed there; nothing in the folders of earlier rounds was changed."
)

FILES = {
    "the lists": ["for_a.md", "for_b.md"],
    "the silences for the report": "SILENCES.md",
    "what was found": [
        "baseline.json",
        "baseline_on_the_110_that_stood.json",
        "outputs.json.xz",
        "caught_nine_in_ten_of_rounds_1_to_4.json",
        "records_after_this_round.sha256",
        "bundles_made.json",
        "faults.json",
        "check_form.json",
        "as_the_harness.json",
        "at_their_place.json",
        "helper_states.json",
        "helper_faults.json",
        "names.json",
        "outside.json",
        "by_hand.json",
        "helper_again.json",
        "records_tests.log",
        "chain.log",
    ],
    "the tools": [
        "tools.py",
        "make_bundles.py",
        "run_all.py",
        "faults.py",
        "check_form.py",
        "as_the_harness.py",
        "at_their_place.py",
        "helper_states.py",
        "helper_faults.py",
        "names.py",
        "outside.py",
        "by_hand.py",
        "helper_again.py",
        "chain_1.sh",
        "chain_2.sh",
        "texts.py",
        "write_result.py",
    ],
    "the records as they stood": [
        "records_as_they_stood.tar.xz",
        "records_as_they_stood.sha256",
        "before/ (make_records.py, cases.json and digests_of_the_cases.json as they stood)",
    ],
    "outside this folder": [
        "reading/records (FORMAT.md, SILENCES.md, CHANGED_BY_A26.md, make_records.py, "
        "write_cases.py, cases.json, digests_of_the_cases.json, test_records.py, "
        "answers/work.py, answers/WORKED.md, five new answers)",
        "reading/compare/round5.json",
    ],
}
