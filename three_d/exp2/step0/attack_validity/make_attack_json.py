"""Writes attack.json: the attack on the draft of step 0 from the side of validity.

The time is read from the clock here, in the command that writes the file. The script
holds the findings as text and computes nothing; the numbers of 'my_own_arithmetic' are
those of drawn_numbers.txt and chances.json beside it.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad"
TEXT = f"{S}/three_d/exp2/step0/draft/text_of_step_0.md"
TEXT_SHA256 = "23573aa4043e8fd3cbb111251a4b6b461ec41c3cc0ed2a5ab031e8dc03f43a3b"

FINDINGS: list[dict[str, Any]] = [
    {
        "id": "V1",
        "where": "section 9, 'What it prints'; section 1, 'No protocol'; sections 0.1 and 2",
        "the_sentence": (
            "Before the long run starts, the gate writes the lines of the later experiment as they "
            "then stand in writing, with the time (proposal): the default of rule 6, or the owner's "
            "own lines if the owner has set them by then. A line that changes after the first look "
            "was made is named in the result as changed after a level of R could be seen."
        ),
        "what_is_wrong": [
            "The result is written once, when the step ends. The owner has not answered the "
            "question about the lines, and the default of the third question says that the curve "
            "goes back to the owner. A line that the owner sets after reading the result cannot be "
            "named in that result. The one guard of the lines ends when it is needed.",
            "Only the lines have a guard. The step shows R's own U and L by row and by band, with "
            "their spreads, at sixteen lengths, on package eyes in the family of the test. The "
            "later protocol is open in every other choice that such numbers can move: which score "
            "and row it reads, how its range is formed, how its check on the length shifts a word, "
            "how many seeds, eyes and scans it has. Section 1 says that the step fixes none of "
            "it. Nothing records how these stood before a level of R was seen.",
            "The judged design is named as a place (0.1) and is not held by digest. Section 2 "
            "holds the grower, the maker, the harness and the texts of 3D-1. Section 12 leans on "
            "the design ('Both forms and their lengths were named before this step'). A later "
            "edit of that file would not be noticed.",
        ],
        "how_i_know": (
            "Sections 0.1, 1, 2, 9 and 12 of the draft. exp2_options/memo/options_for_the_owner.md, "
            "questions 2 and 3. exp2_options/check.json, 'for_the_coordinator', item 2: 'Have the "
            "owner's answer to the second question (the lines) in writing before that step prints "
            "a level'. Digests taken for this attack: judgement.md "
            "cb39de0f556a1821fe08ba9599b1f03cd045bba2435c6fe2f4f85ef6224dbdd8, "
            "options_for_the_owner.md "
            "c7af7669e9733debadcea007f0dd8cb450632e66157edbee4f17bfc5f88b4e14."
        ),
        "how_grave": (
            "It would spoil the experiment that follows, if it is left: a sceptic can say that a "
            "line, the score or the check on the length was chosen with the main arm's level on "
            "package eyes in view, and nothing shows otherwise."
        ),
        "what_the_text_should_say_instead": [
            "Section 2 holds judgement.md and options_for_the_owner.md by digest. The gate takes "
            "both digests again.",
            "The gate writes, with the lines and the time, what the judged design reads: its two "
            "questions; the score and the row (U, row 'all'); the two families; the lengths of "
            "both forms; the numbers of seeds, eyes and scans.",
            "A fixed sentence of the result, whatever comes later: 'At <time>, before the first "
            "look was opened, the lines of the later experiment were <...> and it read U in the "
            "row all. Whatever the later protocol has otherwise was chosen after R's own level on "
            "package eyes could be seen. Its text says so point by point.'",
            "The text says in one place what is left open on purpose: the form (section 8), the "
            "reach (the sentence of 7.2), the development eyes of the later check (section 12). "
            "Everything else stands as the design that is held by digest.",
            "For the coordinator to decide before the text is fixed: whether what goes to the "
            "owner before the lines are the owner's holds R's levels, or the curve as moves from "
            "the look at 8,000 steps, u(k) - u(8), with the spreads. The moves carry all that "
            "section 8 reads, and no level.",
        ],
    },
    {
        "id": "V2",
        "where": "7.1, 'Known before this text'; section 1, 'No answer to the owner's question'; 4.4",
        "the_sentence": (
            "One scan of one eye of the package was checked: eye 2001, random, scan 0, passed C1 "
            "to C4. [...] A level of R says nothing about a gain: no rule is scored on these eyes, "
            "and the levels of 3D-1's rules are of other eyes with another base of U."
        ),
        "what_is_wrong": [
            "That earlier check ran C4 as the maker has it and kept what 4.4 says the step must "
            "drop. The L of the best plain threshold, which the maker's table calls rule 1 of "
            "3D-1, stands for package eye 2001, random, scan 0, in three open files. So the level "
            "of a rule on a package eye exists already, and every reader of the step can open it.",
            "With R's own L from the step a reader can set a network beside a rule on package "
            "eyes. It is a weak pair: another eye, the random family where R is read in the held "
            "one, a level searched on the scan itself, L and not U. But it is the pair that rule "
            "2 keeps out of the step. 'Says nothing about a gain' is more than holds, and the "
            "draft does not tell that the number exists.",
        ],
        "how_i_know": (
            "A search for the key l_of_the_best_threshold finds it in "
            "exp2_options/package/contact_b.json (checks_random_q0.C4.l_of_the_best_threshold), "
            "in exp2_options/package/contact_b.log and in exp2_options/package.json. I do not "
            "repeat the number here, and no file of this attack holds it."
        ),
        "how_grave": "It would mislead a reader.",
        "what_the_text_should_say_instead": [
            "Under 'Known before this text' in 7.1: 'That check kept the L of the best plain "
            "threshold of that scan. It stands in exp2_options/package/contact_b.json, "
            "contact_b.log and exp2_options/package.json. No file of the step repeats it, and the "
            "result sets no number of R beside it.'",
            "In section 1: 'A level of R is no gain', with the same fact in one clause.",
            "In section 13 one line: 'One score of a rule on one scan of one package eye existed "
            "before the step (7.1).'",
            "The later protocol counts eye 2001 and its scan seed 200100 as seen.",
        ],
    },
    {
        "id": "V3",
        "where": "7.1, 'What the rule risks' and 'Why it ends the plan'; 4.3, the bullets on a scan with r = 0",
        "the_sentence": (
            "One scan in 27 draws a G above 37 um (0.0375: arithmetic on the range of G). With 24 "
            "asked scans the chance that at least one does is 0.60. Whether such a scan fails on "
            "an eye of the package is not known."
        ),
        "what_is_wrong": [
            "The draft tells chances where facts can be had. The numbers of a scan are fixed by "
            "its seeds: the maker draws them from numpy.random.default_rng([e, q, family, 0]) and "
            "opens no eye for it. The fixed text of 3D-1 worked out the draws of its own gate "
            "scans and said what followed (addendum 1, B.6; addendum 2, 8.6).",
            "Worked out here: exactly one of the 24 asked scans draws G above 37 um. It is eye "
            "385001, random, scan 5: G 39.4 um, W 35.8 um, m 1.80, fade 1,463 um, r 0.52. No "
            "asked scan has a long grain with a short fade. So the '0.60' is a 1.",
            "Each family has an asked scan with r = 0: random 385001, scans 1 and 2; held 385002, "
            "scan 3. So the three bullets of 4.3 on what is done 'if none of the 12 asked scans "
            "has r = 0', with their chances 0.07 and 0.002, never act.",
            "'What the rule risks' names C1 alone. The one drawn scan of 3D-1 that ever lay "
            "outside a bound failed C2 (c): tube field 7001, scan 1, r 0.877, 0.8975 where 0.90 "
            "is asked (addendum 2, 8.2). C2 (c) is asked in the random family. Two asked random "
            "scans draw r 0.841 and 0.836 (385002 scan 4, 385001 scan 4). On eyes of 3D-1 the "
            "least room of (c) was 0.033 at r 0.9. How a package eye reads there is not known: "
            "the one package scan that was checked had r 0.79 and passed, and its reading of (c) "
            "was not kept.",
            "'A family that fails is a fault of a range' does not always hold by 3D-1's own "
            "ruling. In 8.2 of addendum 2 it found that no range was at fault, that the cause "
            "was the place of a border in the field, and that (c) is printed and not asked "
            "there. It ruled so after the number was seen. On package eyes, whose layers the "
            "maker has read once, a failure can come from the eye. The draft has no word for "
            "that case, and by 7.1 it ends the plan.",
            "The asked scans do not read the corner where 3D-1 found the least room of C1 (a "
            "long grain with a short fade). Four of the 96 training scans draw G above 37 um, two "
            "of them with a short fade: 558009 scan 0 (G 39.8 um, fade 32 um), 558013 scan 5 "
            "(39.0, 26), 558012 scan 4 (38.8, 786), 558014 scan 5 (39.3, 91, W 12.6). They are "
            "printed and not asked, as the draft has it. A reader should know that the corner "
            "lies there.",
        ],
        "how_i_know": (
            "attack_validity/drawn_numbers.py works the rule of volumes.scan_numbers out again "
            "from families.json (it does not run the maker and opens no eye). It gives every "
            "drawn number that the fixed texts of 3D-1 print: the twelve G of eye 6006, r from "
            "0.25 to 0.82, the first scans with r = 0 (6002 scan 1, 6001 scan 1), eye 6005 scan 4 "
            "(G 35.7, D 16.2), tube fields 7001 scan 1 and 7006 scan 2 (r 0.877 and 0.882). Its "
            "output is drawn_numbers.txt. My rough arithmetic for C1 of scan 385001-5 is in "
            "my_own_arithmetic, A2: 0.917 to 0.947 against the bound 0.95."
        ),
        "how_grave": (
            "It would mislead a reader. And it decides whether the plan can end by accident: it "
            "can, on one scan that is known today."
        ),
        "what_the_text_should_say_instead": [
            "The facts in the place of the chances: 'Of the 24 asked scans one draws G above 37 "
            "um: eye 385001, random, scan 5 (G 39.4 um, W 35.8 um, m 1.80, fade 1,463 um). None "
            "has a long grain with a short fade. Each family has an asked scan with r = 0. The "
            "largest r of an asked random scan is 0.841. These numbers were worked out on 6 "
            "December 2026 without opening an eye.'",
            "'The asked scans are the scans of the two threshold eyes, as 3D-1 asked the scans of "
            "its threshold eye. No scan is taken out or added because of what it drew.'",
            "The bullets of 4.3 on the fall-back are struck, or kept with the sentence that they "
            "do not act for the eyes as named.",
            "'If a threshold eye is replaced by the rule of 3.3, its scans draw other numbers. "
            "The numbers of the replacing eye are worked out and written down before its first "
            "scan is made.'",
            "C2 (c) at a high r is named beside C1 as a risk of the rule, with 3D-1's reading of "
            "0.8975.",
            "The coordinator decides in writing, with scan 385001-5 named, what its failing means: "
            "the plan ends (as the draft has it), or the step stops for a written decision (7.4). "
            "The same for a failure whose cause is the eye and not a range. Either is honest if "
            "it is written before the scan is made.",
            "Beside 'printed and not asked': the four training scans with the long grain, by "
            "name.",
        ],
    },
    {
        "id": "V4",
        "where": "8.1, 'Where 0.03 comes from' and 'Why it is kept'; 8.2, rows 1 and 2; section 13, point 2",
        "the_sentence": (
            "So 0.03 is about two standard deviations of the difference between two separate "
            "trainings. [...] R alone can show whether a word that is read after 8,000 steps would "
            "still stand after 16,000. [...] One run with one seed shows a move of R's own U above "
            "0.03 and not one below."
        ),
        "what_is_wrong": [
            "'Two standard deviations' holds for one spread, the pooled 0.0114. The same note "
            "gives arm R's own spread: 0.0187 at 2,000 steps and 0.0051 at 4,000 (its appendix A; "
            "each from three seeds, known within a factor of 0.58 to 4.4). At 0.0187 the line "
            "lies 1.1 standard deviations out.",
            "Section 7.2 assumes that a spread grows as the base of U shrinks. Section 8.1 takes "
            "the spread of prototype eyes as it is. By 7.2's own assumption and the one count "
            "known (5,382), 0.0114 becomes 0.0147 to 0.0176, and the line lies 1.2 to 1.4 "
            "standard deviations out. The two sections rest on two assumptions, each the kinder "
            "one for its own rule.",
            "The draft does not say how often the rule speaks by chance, nor what it misses. By "
            "my arithmetic (A3), if two looks lie as far apart as two trainings: with nothing "
            "moving the run calls for the longer form 3 times in 100 at the pooled spread, 13 in "
            "100 at R's spread of 2,000 steps, and 7 to 11 in 100 if the spread grows as 7.2 "
            "assumes. A true rise of 0.02 is called 27 times in 100. A rise is called nine times "
            "in ten only from 0.051 on. In 3D-1 the U of arm R moved by 0.012 from 2,000 to 4,000 "
            "steps (a move of one arm against itself; pilot information): a rise of that size is "
            "called 13 times in 100.",
            "So a call cannot be told from chance unless the rise lies far above 0.03, and 'does "
            "not call' comes nearly always, whatever is true below 0.03. 'R alone can show "
            "whether a word ... would still stand' and 'shows a move above 0.03' say more than "
            "that. The first also holds for one question only: the second reads H less R, and H "
            "is not seen. Sections 12 and 13 say so; 8.1 does not.",
            "The fixed sentence of row 1 has no word of the schedule. The look at 8,000 steps is "
            "made at 0.55 of the top rate. Section 13, point 3, tells this, and quotes the one "
            "observation that speaks for 'no effect' (the loss of the batches within 1.6 %). The "
            "same note says of the loss on the fixed windows: 'It may be the end of the schedule "
            "that the fixed windows gain from. Then a point inside a run would not stand for the "
            "end of a shorter run' (6.7). If the end of the schedule lifts a score, m is too "
            "large, and the longer form does not mend it: both forms end their schedules.",
        ],
        "how_i_know": (
            "pilot/what_a_successor_must_see.md, section 1 and appendix A; "
            "dynamics/how_they_trained.md, section 3 and 6.7; attack_validity/chances.py and "
            "chances.json (what I assumed is in A3)."
        ),
        "how_grave": "It would mislead a reader: the owner chooses the form on these words.",
        "what_the_text_should_say_instead": [
            "In 8.1, after the arithmetic: 'With the pooled spread a run in which nothing moves "
            "passes the line about 3 times in 100; with the spread of arm R at 2,000 steps, 13 "
            "times in 100. If spreads grow as 7.2 assumes, 7 to 11 times. A true rise is called "
            "nine times in ten only from about 0.05 on. All of this is arithmetic on spreads of "
            "prototype eyes and assumes that two looks lie as far apart as two trainings.'",
            "In the place of 'R alone can show whether ...': 'For the first question the gain "
            "moves as R's own score moves. One run of one seed gives a coarse sign of that move. "
            "It gives nothing for the second question.'",
            "Row 1 ends with: 'The look at 8,000 steps was made at 0.55 of the top rate; a part "
            "of the rise may be the end of the schedule, which a training of 8,000 steps has "
            "too.'",
            "Row 2 ends with: 'This is no sign that 8,000 steps are enough.'",
            "Section 13, point 2: 'One run with one seed can show a rise of about 0.05 or more. "
            "It cannot tell a smaller rise from none.'",
            "Printed beside the rule in every case: the fifteen steps u(k+1) - u(k) and their "
            "standard deviation, so that m can be held against the unrest of the run itself.",
        ],
    },
    {
        "id": "V5",
        "where": "8.1 (p and d); 8.2, row 3 and 'If the curve is not monotone'",
        "the_sentence": (
            "The curve is not monotone. R's own U was highest after P steps (p) and stood at u(16) "
            "after 16,000: lower by d, more than 0.03. [...] A training whose score on new eyes "
            "falls while its training loss still falls fits its 16 training eyes more than eyes."
        ),
        "what_is_wrong": [
            "d holds the highest of nine looks against one look. m holds one look against one. "
            "The source of 0.03 (two standard deviations of a difference of two) does not hold "
            "for the highest of nine.",
            "By my arithmetic (A4), with nothing moving and looks that share nothing, the words "
            "'not monotone' come 15 times in 100 at the pooled spread, 43 in 100 at R's spread of "
            "2,000 steps, and 30 to 40 in 100 if the spread grows as 7.2 assumes. If half of the "
            "variance is shared by the looks of one run: 3, 23, and 11 to 20 in 100. This row "
            "says that the run 'does not clear the shorter one'.",
            "The sentence on fitting reads a cause from one curve. Its second half is true of "
            "every dip: the loss on the fixed windows is of training volumes without changes of "
            "the values. In 3D-1 that loss fell at every doubling in every arm, and the loss of "
            "the batches fell to the end in all 50 runs (the note on the trainings, sections 2 "
            "and 3). So 'falls while its training loss still falls' tells nothing apart.",
            "Row 4 gives two words at once ('this calls for the longer form' and 'not "
            "monotone'). The draft does not say which the owner is to take.",
        ],
        "how_i_know": "8.1 and 8.2 of the draft; attack_validity/chances.json; how_they_trained.md, section 3.",
        "how_grave": "It would mislead a reader.",
        "what_the_text_should_say_instead": [
            "Either a fall is the mirror of a rise: m below -0.03, with the words 'R's own U fell "
            "by ... from 8,000 to 16,000 steps: more than 0.03'. The highest look, its number and "
            "d are printed beside and read by no rule. Then a fall comes by chance as often as a "
            "call does.",
            "Or d keeps a line of its own, with its source: about 0.041 has for the highest of "
            "nine the chance that 0.03 has for m (my draws; the pooled spread; looks that share "
            "nothing).",
            "The sentence 'A training whose score on new eyes falls ... fits its 16 training "
            "eyes more than eyes' is struck. In its place: 'The step cannot say why.'",
            "Row 4 says which word holds, or says that the run gives none.",
        ],
    },
    {
        "id": "V6",
        "where": "7.2, the rule, 'Where 2,225 comes from' and 'Where 500 comes from'",
        "the_sentence": (
            "Assumed here, as the least favourable case: all of that spread is the noise of "
            "counting, which grows as one over the square root of the base. Then a quarter of the "
            "base doubles it. [...] Where 500 comes from. It is the least number of voxels at "
            "which the code of 3D-1 reads a part at all."
        ),
        "what_is_wrong": [
            "'The least favourable case' is not shown. The draft says why the growth may be "
            "slower. It may also be faster in the part between eyes: fewer vessels throw the "
            "mask, and by the package's own document its eyes differ more from each other than "
            "the prototype's did (0.17 against 0.10 in the length of the superficial bed; "
            "docs/model.md at the commit, section 10, item 9). It is an assumed case, no bound.",
            "2,225 is a quarter of the least prototype field. The spreads that are doubled were "
            "measured on the two test eyes of 3D-1. Their base is not in the open texts; it lies "
            "between 8,900 and 12,823. A quarter of that is 2,225 to 3,206. The draft took the "
            "end at which the plan ends latest.",
            "The number rests on the default lines (0.03 apart). Rule 6 says the step reads "
            "nothing against them. 8.1 says that its rule stays if the owner sets other lines; "
            "7.2 says nothing.",
            "The 0.018 to 0.028 that are doubled are a floor. The judged design goes on: "
            "'further if eyes differ, and further again by the shift for the move'. The draft "
            "leaves that out.",
            "500 is the least number for a pair of C1, for C3 (ii) and for a sample of the rate "
            "e (addendum 2, 6.1 and 6.3; scores.py, LEAST_OF_A_PART). No code of 3D-1 asks 500 "
            "voxels of U: U is a number whenever one of its counts is above 0 (scores.py, "
            "ratio). The source does not bear on U. The number is a judgement and nothing else.",
            "The rule can hardly act, and the draft does not say so. It was written with 5,382 "
            "known and ends the plan below 2,225. By my arithmetic (A5), with that one eye as "
            "all that is known, it ends the plan fewer than 1 time in 1,000 if package eyes "
            "differ from each other by a quarter, and 1 time in 75 if they differ by four "
            "tenths. The median then lies below 8,900 in 8 to 10 of 10 cases: the middle "
            "sentence is the outcome that is all but known.",
            "At the count that is known the same assumption already widens the reach to 0.023 "
            "to 0.043 from a line, where 0.03 lie between the lines. The stop stands at 0.036 "
            "to 0.056. So the draft's own judgement ('no word for any gain within 0.036 of a "
            "line is not worth its hours') is nearly met at the count that is expected, and the "
            "plan goes on there.",
        ],
        "how_i_know": (
            "7.2 of the draft; 3D-1's protocol, 3.4; judgement.md, section 3, the table of the "
            "ways to end; harness/scores.py, lines 38 to 43 and 181 to 232; addendum 2, 6.1; "
            "S/wt/eyes_8afc4d2/docs/model.md, lines 1367 to 1370; attack_validity/chances.json."
        ),
        "how_grave": (
            "It would mislead a reader: the stop reads as a safeguard and by what is known it "
            "will not act; the number has no meaning beyond one assumption."
        ),
        "what_the_text_should_say_instead": [
            "'Assumed here, as one case' in the place of 'as the least favourable case', with "
            "both ways in which the truth may differ.",
            "'By what is known this rule will not end the plan. It is a backstop against package "
            "eyes with far fewer such voxels than the one eye counted.'",
            "The middle sentence carries its arithmetic: 'Under the assumption of 7.2, with the "
            "median base that was found, the reach of the judged design becomes x to y from a "
            "line (planned: 0.018 to 0.028; the lines lie 0.03 apart).' The script works x and y "
            "out from the median.",
            "'500 is a judgement. The code of 3D-1 uses that number for other parts (a pair of "
            "C1, the rate e); it asks no least number of U.'",
            "One sentence on the lines, as 8.1 has it: whether 2,225 stays if the owner sets "
            "other lines.",
        ],
    },
    {
        "id": "V7",
        "where": "3.3; 7.2, 'Between the stop and the prototypes'; section 13, point 8",
        "the_sentence": (
            "The eye is grown with the package's defaults; the step sets no parameter. [...] Eyes "
            "of the package have fewer voxels under another vessel than the prototype fields had."
        ),
        "what_is_wrong": [
            "Rule 4 names the commit and the field. It names no parameters. Growing with the "
            "defaults is this text's choice. It is not marked as a proposal and is not in the "
            "list of section 14.",
            "The choice bears on the very count of 7.2. The package has two rules for which "
            "arteries and veins a network draws (parameter stems). The default keeps what a "
            "fundus photograph shows and lets thinner vessels end in stems. By the package's own "
            "document at the commit that leaves 'too few labelled vessels': 2.71 mm per mm^2 and "
            "7.6 crossings of a labelled artery and vein in a field, where real pictures have 4.4 "
            "and 17.2. With every row drawn the same eyes have 3.97 and 20.2.",
            "U counts voxels under a vessel of 10 um or more. The prototype networks of 3D-1 "
            "were most likely made with every row drawn (the package note, 1.5; it could not "
            "check). So a low base of U is, as far as is known, a property of the default rule "
            "and not of package eyes as such. The fixed sentence says 'eyes of the package'. "
            "Section 13 lists the limits and not this one.",
        ],
        "how_i_know": (
            "S/wt/eyes_8afc4d2/docs/model.md, lines 1304 to 1313 (item 1), 2216 (stems, default "
            "1) and 2259 to 2288 (12.6); package/what_it_can_supply.md, 1.1, 1.4 (item 3) and 1.5."
        ),
        "how_grave": "It would mislead a reader: the owner would read the count as a fact about the package's eyes.",
        "what_the_text_should_say_instead": [
            "3.3 marks the defaults as a proposal and names the one that matters: stems = 1, "
            "kept segments and stems.",
            "The fixed sentence of 7.2: 'Eyes of the package, grown with its default rule for "
            "which vessels are drawn, have fewer voxels under another vessel than the prototype "
            "fields had.'",
            "Section 13, point 8, adds: 'The eyes are grown with the package's default rule for "
            "which vessels a network draws. By the package's own document it draws fewer vessels "
            "of 15 to 23.5 um than real pictures show, and fewer than half of their crossings of "
            "an artery and a vein. U rests on such places.'",
            "For the coordinator: whether the count, and nothing else, is also made with stems = "
            "0 on a few of the 22 eyes, so that the result can say what the default costs. That "
            "grows eyes with a parameter, which rule 4 does not speak of.",
        ],
    },
    {
        "id": "V8",
        "where": "Status, second sentence from the end; section 14, point 1",
        "the_sentence": (
            "A later need is an addendum beside it with a digest of its own, written before the "
            "first look of section 6 is made, or not at all (proposal; the protocol of 3D-1 had a "
            "like rule in its section 6)."
        ),
        "what_is_wrong": [
            "The rule of 3D-1 was: 'an addendum is written before the gate or not at all, and "
            "never after a score was seen'. The draft's is later: before the first look. By then "
            "the counts, the checks, stops.json, the sealed looks of the rehearsal and the loss "
            "of the whole long run stand. An addendum could change a rule of section 7 or 8 with "
            "its inputs in view. Section 7 says 'Nothing is drawn again, moved or mended so that "
            "a rule passes'; this sentence leaves a door for it.",
            "'A like rule' says more than holds.",
        ],
        "how_i_know": "3D-1's protocol, section 6, lines 770 to 772; sections 7 and 11.3 of the draft.",
        "how_grave": (
            "It would mislead a reader, and it leaves a way to change a rule with its inputs in view."
        ),
        "what_the_text_should_say_instead": [
            "'An addendum is written before the first eye is grown, or not at all. After that, "
            "what is not as this text says goes into DISCLOSURES.md and changes no rule.'",
            "Or at the least: 'No addendum touches section 7 once checks.json or counts.json "
            "exist, nor section 8 once the long run has started.' And 'a stricter rule' in the "
            "place of 'a like rule' for 3D-1.",
        ],
    },
    {
        "id": "V9",
        "where": "section 12",
        "the_sentence": "It answers A10 in part.",
        "what_is_wrong": [
            "The answer holds as far as it goes. The quote of A10 is exact, the departure (a "
            "score on development eyes where A10 asks for the training side) is named, and "
            "nothing is claimed that the step does not do.",
            "One clause of A10 is passed over. A10 asks that the arm has 'a rate and a number of "
            "steps of its own, fixed by a rule ... and more than one initialisation'. The rule of "
            "section 8 reads one initialisation, seed 90. Section 13 tells 'one seed'; section 12 "
            "does not hold it against A10.",
            "'It chooses no number of steps by itself' is true of the rule. The sixteen looks "
            "can still suggest a third length, shorter or longer. The draft does not say that a "
            "third length is no outcome of the step.",
        ],
        "how_i_know": "exp1/COORDINATOR.md, lines 49 to 66 (A10); sections 8, 12 and 13 of the draft.",
        "how_grave": "It is unclear.",
        "what_the_text_should_say_instead": [
            "In the second list of section 12: 'A10 asks for more than one initialisation. The "
            "step has one. The seeds of the later experiment are its initialisations; the rule of "
            "section 8 rests on one.'",
            "'A length other than the two forms is no outcome of this step. Whoever proposes one "
            "after the looks does so with the curve in view and says so.'",
        ],
    },
    {
        "id": "V10",
        "where": "section 12, 'What limits the departure'; section 14, point 22; 8.2, 'Beside the rule'; 3.2, last paragraph",
        "the_sentence": (
            "And (proposal for the later protocol, which this text cannot fix) the later "
            "experiment takes other development eyes for that check than 385003 to 385006, so "
            "that the eyes that helped to choose the form are not the eyes on which the move of a "
            "difference is measured."
        ),
        "what_is_wrong": [
            "My answer to the question whether these eyes can still serve: for trials and for "
            "setting anything that is no check, yes. For the later check on the length, only "
            "with what was done on them said. The form will have been chosen on them, and R's "
            "curve on them is known.",
            "The text cannot bind the later protocol. It can mark the eyes now. The entry of the "
            "register (3.2) holds the commit and the digest. It does not say what was done on "
            "which eyes.",
            "Other eyes mend the reuse of eyes. They do not make the later check blind. For the "
            "first question the move of the difference is the move of R (8.1). The step prints "
            "u(8) - u(4) and the whole curve, from a run on the same 96 training volumes that the "
            "later arm R trains on. So the size of the move that the later check will meet for "
            "its first question is seen before that check is written. This is on purpose (the "
            "judged design wants the long run before anything is fixed). The draft does not say "
            "it.",
        ],
        "how_i_know": "sections 3.2, 8.1, 8.2 and 12 of the draft; judgement.md, section 3, 'Training'.",
        "how_grave": "It would mislead a reader of the later experiment, if it is not said.",
        "what_the_text_should_say_instead": [
            "The register is given the use with the seeds: '385003 to 385006: development eyes "
            "of step 0; arm R was scored on them at sixteen lengths; the form was chosen with "
            "them. 385001, 385002: threshold eyes of step 0; the checks were asked of them. "
            "558001 to 558016: training eyes of step 0.'",
            "In section 12: 'Other eyes do not make the later check blind for the first "
            "question. R's own move from 4,000 to 8,000 steps is seen in this step, inside a "
            "longer schedule, before that check is written. That is meant; the later protocol "
            "says it.'",
        ],
    },
    {
        "id": "V11",
        "where": "section 13; section 9, 'What the result holds'; 6.4, last paragraph",
        "the_sentence": (
            "The limits of section 13, word for word. [...] Of its own training 3D-1 showed that "
            "the same run gives the same weights twice with two threads (addendum 2, section 5)."
        ),
        "what_is_wrong": [
            "The limits are told well: one seed, a look inside one length, a side branch whose "
            "beds no panel has judged, scratch code, a frozen copy of the instrument, assumed "
            "physics, no solved flow, a flat retina. One is missing. The result carries section "
            "13 word for word, and section 13 does not say that every number was made with the "
            "preset angiovue_3mm, which is under a notice of its own. Rule 4 and section 9 say "
            "it; the result that the owner reads would not.",
            "A call for the longer form does not show that 16,000 steps are enough. No look "
            "lies beyond 16,000. The draft does not say so.",
            "3D-1 showed the same weights twice for runs of 30 steps (addendum 2, section 5: "
            "'30 steps, first gate; ... 30 steps, second pass'). The draft leaves the 30 steps "
            "out. For 200 steps run C of the rehearsal will show it. For a run of 16,000 steps "
            "that is cut and started again nothing shows it.",
            "A threshold that lies at the end of its grid (0.05 or 0.95) has no word. In 3D-1 "
            "one threshold did, for another answer (P large; the pilot note, section 4); for U "
            "the thresholds lay at 0.20 to 0.60. A look whose cut for U is the first or the last "
            "value would be read like any other.",
        ],
        "how_i_know": "sections 6.4, 9 and 13 of the draft; addendum 2, section 5; the pilot note, section 4.",
        "how_grave": "It is unclear.",
        "what_the_text_should_say_instead": [
            "Section 13, point 8, begins: 'Every number of the step was made with the preset "
            "angiovue_3mm, which is under a notice of its own. No picture, array or label of the "
            "step leaves its folder.'",
            "Section 13, a new point: 'That the longer form is long enough. A call says that "
            "8,000 steps may be too few; no look lies beyond 16,000.'",
            "6.4: 'for runs of 30 steps' after 'twice'. And: 'That a run of 16,000 steps which "
            "is cut and started again gives the same weights is not shown.'",
            "6.2: every look names a threshold that is the first or the last value of the grid.",
        ],
    },
    {
        "id": "V12",
        "where": "section 9, 'What the step never writes and never prints'; rule 2",
        "the_sentence": "a score of a rule on any eye, the two numbers of 4.4 among them;",
        "what_is_wrong": [
            "Rule 2 and this list hold for the step. The step ends and its cache stays: 16 held "
            "volumes of the development eyes with their truth, on which R's levels are known. "
            "From then until the later protocol is fixed, nothing in the text keeps a rule off "
            "those volumes. A rule takes about 22 s a volume (memo/cost.json). Whoever does it "
            "has the first question's difference on development eyes before a line is fixed.",
        ],
        "how_i_know": "sections 9 and 11.1 of the draft; memo/cost.json, rules_a_test_volume.",
        "how_grave": (
            "It would spoil the experiment that follows, if a rule is scored on the step's "
            "volumes before the later protocol is fixed. The text cannot prevent it; it can say "
            "it and leave a mark."
        ),
        "what_the_text_should_say_instead": [
            "'Until the protocol of the later experiment is fixed by its digest, no rule is "
            "scored on any volume of the step's cache, by anybody. The step writes a file "
            "cache/NO_RULE_BEFORE_THE_PROTOCOL.md with this sentence, the time and the digest of "
            "this text. The later protocol says whether that held.'",
        ],
    },
    {
        "id": "V13",
        "where": "6.2, point 2; section 9, the list of what is never written; 11.1, point 13",
        "the_sentence": "The scores of this search are used to choose and are not written.",
        "what_is_wrong": [
            "The scores of the search are R's L and U in its own family (random) on the "
            "threshold eyes. Beside R's scores in the held family they tell how much R loses on "
            "physics that it has not seen: the ground of the second question. The original "
            "evaluate.py writes them (best_mean_score_in_the_search, scores, per_volume). 6.2 "
            "says that the step does not. They are not in the list of section 9, and no test of "
            "11.1 holds it; the tests name the two numbers of C4 only.",
            "scores.py gives far more for a volume than a look may hold: K2, K3 and Kv, P on "
            "three labels, the rate e, the Dice of the tail, and beside every P the Dice of "
            "marking every pixel, which is a floor of a rule. 6.2 lists what a look holds. No "
            "test holds the list.",
        ],
        "how_i_know": "exp1/harness/evaluate.py, lines 131 to 190; exp1/harness/scores.py, lines 389 to 403 and 466 to 517.",
        "how_grave": "It is unclear.",
        "what_the_text_should_say_instead": [
            "Section 9, the list: 'a score of R in its own family: the scores of the threshold "
            "search'.",
            "11.1, point 13: 'looks.json and the result hold the names that 6.2 lists and no "
            "other name that scores.py gives; no score of the threshold search reaches a file.'",
        ],
    },
    {
        "id": "V14",
        "where": "10.2, first paragraph; 10.1, the row of the rehearsal",
        "the_sentence": (
            "When a training of 3D-1's harness did not run ahead, a step took 1.67 and 1.94 s at "
            "loads of 5.9 and 6.6 (harness/timing.json, earlier_measurements). [...] against 2.3 s "
            "in a quieter hour"
        ),
        "what_is_wrong": [
            "The same record has a third measurement without priority: 0.37 s a step at a load "
            "of 5.4. All three rows were taken at nice 15 (harness/README.md, section 6). So "
            "without priority a step took 0.37 to 1.94 s; the draft tells the two slow ones.",
            "'A quieter hour' is not what the record says. The load was 5.4 against 5.9, and the "
            "README says: 'the load average says little of what a step costs (the other runs of "
            "that hour used the disk more than the processors)'.",
        ],
        "how_i_know": "exp1/harness/timing.json; exp1/harness/README.md, lines 204 to 217.",
        "how_grave": "It is unclear. It bears on the cost and on no rule.",
        "what_the_text_should_say_instead": [
            "'At nice 15 a step took 0.37, 1.67 and 1.94 s in three measurements (loads 5.4, 5.9 "
            "and 6.6); what else ran decided it, not the load. At the slow end the long run takes "
            "7.4 to 8.6 hours.' And '2.3 s in the third measurement' in the place of 'in a "
            "quieter hour'.",
        ],
    },
]

ARITHMETIC: list[dict[str, Any]] = [
    {
        "id": "A1",
        "what": "The numbers that the unchanged maker draws for the scans of the step",
        "how": (
            "drawn_numbers.py reads exp1/volumes/families.json and works out eleven uniform "
            "numbers from numpy.random.default_rng([field, q, family number, 0]), in the order "
            "of draws.order, by the law and the range of the table. It does not import the "
            "maker and opens no eye, volume, truth or score. It refuses a field from 444001 to "
            "444999. Output: drawn_numbers.txt."
        ),
        "held_against": (
            "Every drawn number that the fixed texts of 3D-1 print, and all agree: G of the "
            "twelve gate scans of eye 6006 (addendum 1, B.6); their r from 0.25 to 0.82 and the "
            "first scans with r = 0, 6002 scan 1 and 6001 scan 1 (addendum 2, 8.4); eye 6005 "
            "scan 4, G 35.7 and D 16.2 (6.1); tube fields 7001 scan 1 and 7006 scan 2, r 0.877 "
            "and 0.882, p 1.325 and 1.497 (8.2)."
        ),
        "result": {
            "asked_random_12": (
                "G 5.1 to 39.4 um; one above 37 um (385001 scan 5: G 39.4, W 35.8, m 1.80, fade "
                "1,463, r 0.519, p 1.72); one more above 30 um (385001 scan 1: 32.8); r = 0 in "
                "385001 scans 1 and 2; largest r 0.841 (385002 scan 4) and 0.836 (385001 scan 4)"
            ),
            "asked_held_12": (
                "G 5.4 to 26.6 um; none above 30 um; r = 0 in 385002 scan 3; largest r 0.860 "
                "(385002 scan 0), where C2 (c) is not asked"
            ),
            "printed_training_96": (
                "G above 37 um in 4: 558009 scan 0 (39.8, fade 32), 558012 scan 4 (38.8, fade "
                "786), 558013 scan 5 (39.0, fade 26), 558014 scan 5 (39.3, fade 91, W 12.6); r "
                "above 0.85 in 5, the largest 0.898 (558001 scan 5); r = 0 in 19"
            ),
            "printed_development_16": (
                "no G above 37 um (largest 33.3); r above 0.85 in 2 (385004 scans 0 and 3: 0.882 "
                "and 0.874); r = 0 in 2"
            ),
            "the_fall_back_of_4.3": "does not act: each family has an asked scan with r = 0",
        },
        "the_draft_has": (
            "a chance of 0.60 that one of 24 draws G above 37 um; 0.07 that none of 12 has r = "
            "0; 0.002 that none of 28 has it. As chances all three are right (I made them "
            "again). As statements about these scans they are a yes, a no and a no."
        ),
        "assumed": "nothing; this is the maker's own rule, held against 3D-1's printed numbers",
    },
    {
        "id": "A2",
        "what": "What C1 may read on the asked scan with the long grain (385001, random, scan 5)",
        "how": (
            "By the form of 3D-1's protocol, 2.4, the normal numbers of two neighbouring samples "
            "correlate with exp(-(12.5 / G)^2): 0.9042 at G = 39.4 um. A made volume reads "
            "higher. I took, wherever a fixed text gives G and the reading of C1, the share that "
            "is left of one minus that correlation: 0.87 and 0.67 at the corners with G = 40 um "
            "(0.9190 and 0.9374), 0.56 at the point inside the ranges (0.9482), 0.59 for eye "
            "6005 scan 4 (0.9317 at 35.7 um), 0.72 on eye 6006 at 35 um (0.914), and 0.77 on the "
            "one package scan (0.8481 at 26.7 um; contact_b.json)."
        ),
        "result": (
            "0.917 to 0.947 for scan 385001-5, against the bound 0.95; 0.926 with the share of "
            "the one package scan. The four training scans with G above 37 um: 0.914 to 0.948."
        ),
        "assumed": (
            "that the share seen on prototype eyes and on one scan of one package eye spans what "
            "a package eye gives at this corner. This scan has a long fade, a wide shape and a "
            "strong tail; 3D-1 found the least room with a short fade, a narrow shape and a weak "
            "tail. It is a rough guide and no forecast of the check."
        ),
    },
    {
        "id": "A3",
        "what": "How often the rule of section 8 calls for the longer form by chance, and what it can see",
        "how": (
            "m = u(16) - u(8) is the difference of two looks. I took the spread of a look as the "
            "spread of U (row all) between trainings of 3D-1 that differ in their seed alone, and "
            "the two looks as far apart as two trainings (the draft's own reading: the square "
            "root of 2 times the spread). The chance is then the upper tail of a normal number "
            "at (0.03 - true rise) over that. chances.py; chances.json, section_8."
        ),
        "result": {
            "pooled spread 0.0114 (the draft's)": (
                "sd of m 0.0161; the line lies 1.86 sd out; a call with nothing moving 3.1 in "
                "100; a true rise of 0.012 called 13 in 100, of 0.02 27, of 0.03 50, of 0.04 73, "
                "of 0.05 89; called nine times in ten from 0.051"
            ),
            "arm R at 2,000 steps, 0.0187": (
                "sd of m 0.0264; 1.13 sd; a call with nothing moving 12.8 in 100; nine times in "
                "ten from 0.064"
            ),
            "arm R at 4,000 steps, 0.0051": (
                "sd of m 0.0072; 4.2 sd; a call with nothing moving 0.002 in 100; nine times in "
                "ten from 0.039"
            ),
            "pooled, grown as 7.2 assumes for a base of 5,382 (0.0147 to 0.0176)": (
                "1.45 to 1.21 sd; a call with nothing moving 7.4 to 11.4 in 100"
            ),
            "pooled, at the stop of 7.2 (0.0228)": "0.93 sd; 17.6 in 100",
            "if half of the variance is shared by the looks of one run (pooled)": (
                "sd of m 0.0114; 2.6 sd; 0.4 in 100; nine times in ten from 0.045"
            ),
        },
        "assumed": [
            "normal noise, the same at every look",
            "a look inside a run moves as the end of a training does (not known: the look at "
            "8,000 steps is made at 0.55 of the top rate)",
            "16 volumes of 4 eyes spread as 12 volumes of 2 eyes did",
            "thresholds set anew at every look, as every run of 3D-1 set its own",
            "the spreads of prototype eyes; the pooled one rests on 11 groups of three seeds, "
            "and a single arm's is known within a factor of 0.58 to 4.4 (the pilot note, 2.1)",
            "one-sided: the rule reads a rise",
        ],
        "read": (
            "At the draft's own number the rule seldom calls by chance. It is not shown that "
            "this number holds for arm R on package eyes: the two other numbers that are open "
            "give 13 in 100 and 7 to 11 in 100. And the rule sees only a large rise. So one run "
            "of one seed can bear 'a rise of about 0.05 or more was seen'. It cannot bear 'the "
            "shorter form is enough'."
        ),
    },
    {
        "id": "A4",
        "what": "How often the words 'not monotone' come by chance (d above 0.03)",
        "how": (
            "400,000 sets of nine looks (8,000 to 16,000 steps), normal noise with the spread of "
            "a look, nothing moving; d is the highest of the nine less the last. Generator "
            "seeded [20261206, 80]. chances.py; chances.json, the_four_rows_when_nothing_moves."
        ),
        "result": {
            "looks that share nothing": (
                "15 in 100 at the pooled spread; 43 at arm R's spread of 2,000 steps; 30 to 40 "
                "if the spread grows as 7.2 assumes; 53 at the stop of 7.2; 0.01 at arm R's "
                "spread of 4,000 steps"
            ),
            "half of the variance shared by the looks of a run": "2.7; 23; 11 to 20; 35",
            "with a true rise of 0.012 over the nine looks, looks that share nothing": (
                "7 in 100 at the pooled spread; 33 at arm R's spread of 2,000 steps"
            ),
            "a line for d with the chance that 0.03 has for m": (
                "0.041 (looks that share nothing) or 0.037 (half shared), at the pooled spread; "
                "1,000,000 sets, generator [20261206, 81]"
            ),
        },
        "assumed": "as A3; and that the nine looks have the same true level",
    },
    {
        "id": "A5",
        "what": "Whether the rule of 7.2 can act, and what its assumption gives at the count that is known",
        "how": (
            "Eye 2001 has 5,382. I took the base of an eye as log-normal, eye 2001 as one draw, "
            "and the centre as known no better than that draw says. Spread between eyes: 0.127 "
            "is what the range of the eight prototype fields gives (3,923 over 2.847 for eight "
            "draws, over their middle); 0.25, 0.40 and 0.60 are larger. 200,000 sets of 22 eyes "
            "each. chances.json, section_7_2."
        ),
        "result": {
            "chance that 7.2 ends the plan": (
                "0 in 200,000 sets at 0.127; 2 in 10,000 at 0.25; 1.3 in 100 at 0.40; 6 in 100 "
                "at 0.60"
            ),
            "chance that the median lies below 8,900 (the middle sentence)": (
                "100, 98, 90 and 81 in 100"
            ),
            "reach of the judged design under 7.2's own assumption": (
                "planned 0.018 to 0.028 from a line; at 5,382: 0.023 to 0.036 (against the least "
                "prototype field) or 0.028 to 0.043 (against the greatest); at 2,225: 0.036 to "
                "0.056 or 0.043 to 0.067. The lines lie 0.03 apart."
            ),
            "a quarter of the base at which the spreads were measured": (
                "2,225 to 3,206: the two test eyes of 3D-1 lie somewhere between 8,900 and "
                "12,823, and the open texts do not say where"
            ),
        },
        "assumed": (
            "the log-normal form; one eye as all that is known; for the reach, the draft's own "
            "assumption that a spread grows as one over the square root of the base"
        ),
    },
    {
        "id": "A6",
        "what": "Numbers of the draft that I made again",
        "result": [
            "the rate at the looks: rate_factor(999, 16000) = 0.9996, (7999) = 0.546, (15999) = "
            "0.010; 800 steps of warm-up",
            "14.8 passes: 32,000 windows of 64 x 64 over 96 fields of 304 x 304 is 14.77; 23.6 "
            "for 16,000 windows over 30",
            "136 volumes = 96 + 12 + 12 + 16; 24 first scans and 112 further ones",
            "P(G above 37 um) = ln(40 / 37) / ln(8) = 0.0375; 0.60 for 24 scans, 0.37 for 12; "
            "0.8^12 = 0.069; 0.8^28 = 0.002",
            "0.0114 x sqrt(2) = 0.0161; twice that 0.0322",
            "the hours of 10.1 add up to 2.41 and 3.38; the long run is 4,322 to 4,964 s; "
            "16,000 x 1.67 s and x 1.94 s are 7.4 and 8.6 hours",
            "the megabytes of 10.4 add up to 377 and 475",
            "192,000 and 384,000 steps",
            "the four rows of 8.2 take every pair of m and d once: d is at least 0 and at least "
            "-m, so m below -0.03 lies in row 3",
            "the maker's digest from the two digests of its files",
        ],
    },
]

FOUND_RIGHT: list[str] = [
    f"The text that I attacked has the digest {TEXT_SHA256}, which write.json names.",
    "Every digest of section 2 (18 files, the 43 files of the instrument, the 52 files of the "
    "grower) and the maker's digest. The grower stands at commit 8afc4d21..., tree 4c88768b..., "
    "with a clean tree and no compiled file (git with --no-optional-locks).",
    "The three quotes: A10 (COORDINATOR.md, lines 54 to 56), 3D-1's protocol 4.2 ('No score on "
    "a threshold or test field enters this decision'), and the note on the trainings ('cannot "
    "be met with any assurance at a length that this machine can run').",
    "The ten rules of 0.3 stand as the coordinator gave them; I found none weakened.",
    "No seed of the test range can be touched by what the text describes. Its only numbers "
    "from that thousand are the four bounds of the closed ranges (444001, 444999, 44400100, "
    "44499999). The seeds are named lowest first and are to be entered into the register on "
    "the day of fixing. 90 and 91 are no training seeds of the register.",
    "No sentence tells a difference between two arms of 3D-1, or between an arm and a rule, "
    "as a finding or a hint. What the draft takes from 3D-1 are spreads, times, counts of "
    "geometry, readings of checks and a loss of one arm against itself.",
    "The step writes no difference between two arms and none between an arm and a rule. Of "
    "C4 it keeps the Dice on the tail label, the lift, counts and the verdict; none of these "
    "gives the level of a threshold. checks.py does return that level under the two names "
    "that 4.4 gives, one of them inside 'forms'.",
    "The scores of the rehearsal are sealed, and no score of the threshold search is to be "
    "written (but see V13).",
    "What ends the plan and what calls for the longer form are rules with numbers, read by a "
    "script from files, fixed before anything runs. Each number has a source or is called a "
    "judgement. 7.3 fixes beforehand that no level of R ends the plan.",
    "The bounds of the checks in 4.3 are those of families.json. The clause 'reads no pair' "
    "is 3D-1's (addendum 2, 8.5).",
    "'A count does not depend on the family or on the scan': so by 3D-1's protocol, 3.3, and "
    "by volumes.shown.",
    "The generators: [0, 90, 16000] and [0, 91, 200] for windows, [0, 99] for the fixed "
    "windows; set_seed before the network is built (train.py).",
    "The schedule, the window, the batch, the loss weights, AdamW and its numbers, the log "
    "every 50 steps, the thresholds and the tie of 0.002, 'the higher of two equally near': "
    "all as train.py, evaluate.py and addendum 2, 1.2, have them.",
    "The four growing lines stand in docs/model.md of the commit (lines 1455 to 1458), and the "
    "flow is not solved by default.",
    "Section 12 does not claim that the step keeps A10's 'training side only'. It says where "
    "it departs and why.",
    "Section 13 tells: one seed, the look at 8,000 steps inside a longer schedule, one arm, "
    "three degrees of freedom between eyes, checks only on scans that were read, a side branch "
    "and beds that no panel has judged, scratch code, a frozen copy of the instrument, assumed "
    "physics, no solved flow, a flat retina, one machine, and that a typed command cannot be "
    "ruled out.",
    "The 39 numbers of write.json have sources that I could open, but for those in closed "
    "places; I found none wrong beyond what the findings say.",
    "The way of 4.4 (C4 on threshold and training eyes only, the two names dropped) lets no "
    "level of a rule into a file of the step. From the side of validity I would confirm it, "
    "with V2 told beside it.",
]

NOT_CHECKED: list[str] = [
    "Whether the step can be built and run as written: another reader has that question. I "
    "did not open three_d/exp2/step0/attack_run.",
    "Whether the grower at the commit grows the 22 seeds, and whether the frozen instrument "
    "and the scratch truth read them. Nothing was grown. One package eye (2001) is all that "
    "anybody has put through the maker.",
    "How a package eye reads C1 at a long grain and C2 (c) at a high r. A2 is rough "
    "arithmetic; for C2 (c) I have no number of a package eye at all.",
    "How far two looks of one run lie apart, and whether the end of the schedule lifts a "
    "score. Nobody has measured either. A3 and A4 rest on spreads between trainings.",
    "The spreads of the pilot note themselves: scores.json and the records of the runs are "
    "closed to me. I took the note's numbers as they stand.",
    "Which rule for the drawn vessels made the prototype networks of 3D-1 (V7 rests on the "
    "package note's 'most likely').",
    "The base of U of eyes 6007 and 6008: not in the open texts.",
    "The second making of 'the scan could show' through the adapter (the author's "
    "disagreement 11), and whether a role of the 12-role table is read rightly by the "
    "13-role copy of the instrument. I read no code of the frozen scene for it.",
    "The Python with PyTorch, which lies in a closed folder, and the memory of a training "
    "with 96 volumes.",
    "The search of the register in the folders that are closed to it.",
    "Whether the hours of 10.1 hold beyond their sum; I made the sums again and read "
    "queue.log for the five trainings of 8,000 steps (2,161 to 2,482 s).",
    "The owner's memo beyond its three questions, and whether the owner has answered since.",
    "What I ran, for the record. Read-only commands: sha256sum, wc, grep, ls of open folders "
    "(the top of exp1/harness and the names of exp1/harness/runs among them; no closed folder "
    "was listed or opened), git rev-parse, status and log with --no-optional-locks in the "
    "grower, df, date. Two scripts of my own at nice 15 with /opt/vev/bin/python -I -B: "
    "drawn_numbers.py and chances.py. I read queue.log; I opened no scores.json, no "
    "record.json, nothing under makings or rules. I drew the scan numbers of fields of the "
    "step (385001 to 385006, 558001 to 558016) before the text is fixed and before they are "
    "in the register; no eye was grown and no field from 444001 to 444999 was drawn. Nothing "
    "under three_d/exp1 was changed or run. I wrote only into "
    "three_d/exp2/step0/attack_validity.",
    "My folder lies inside the step's folder. Three of its files name the closed range as "
    "closed (attack.json, drawn_numbers.py, make_attack_json.py), and drawn_numbers.txt holds "
    "the drawn numbers of scans of the step. The search of the gate (11.2, point 10) will "
    "meet these lines unless the folder is listed there or moved.",
]


def main() -> int:
    found = {
        "written_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "verdict": "to be mended from the list",
        "findings": FINDINGS,
        "my_own_arithmetic": ARITHMETIC,
        "what_i_checked_and_found_right": FOUND_RIGHT,
        "not_checked": NOT_CHECKED,
    }
    out = HERE / "attack.json"
    out.write_text(json.dumps(found, indent=1, ensure_ascii=False) + "\n")
    print(out, found["written_utc"], len(FINDINGS), "findings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
