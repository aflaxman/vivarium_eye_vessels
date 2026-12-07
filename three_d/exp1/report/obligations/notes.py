"""What this step leaves to the coordinator, and what it did not do or check."""

from typing import Dict, List, Union

NOTES: Dict[str, Union[List[str], str]] = {
    "for_the_coordinator": [
        "THE GUARD'S WORD HAS NO SENTENCE OF ITS OWN ON WHAT FOLLOWS. The cells 'what follows' of section 5 "
        "speak of pass, fail and a plain 'not decided'. FORMAT 2.9 gives the word 'not decided: not trained "
        "out' only the sentences marked 'always', and making 1 names none of 'S1 has not failed', 'as fail' "
        "(S2) and 'R1 is read as it falls' (S5). So the fixed texts do not say whether the guard's word "
        "counts as 'has not failed' for the signal volume. What holds under any reading: no row has a pass, "
        "so the leave of S2's pass ('a volume with random physics may be written') was not earned and the "
        "condition 'if S2 passes' in both cells of S1 is not met; 'the truth is written now' and 'the stack "
        "as built never' hold whatever the words. The sentence of defaults at the end of section 5 names two "
        "conditions for a signal volume (the checks pass; S1 has not failed) and the table a third (S2 "
        "passes): the report quotes both and leaves the choice to the owner (obligations in part K).",
        "KEYS BESIDE THE WORD THAT HOLD OUTCOMES OF TESTS. Under the guard making 1 still fills, from the "
        "differences, keys of 'extra' such as word_of_the_score (S2), counts_in (S2x), z_loss_not_told (S3), "
        "passes_on and stays_on (S5). A26, point 14, names the keys that hold the guard's word; "
        "word_of_the_score is not among them and holds a word of a test. Both makings agree in it, so it is "
        "no fault between them. By A26, point 18, the report carries none of these keys: 'only its "
        "differences as numbers'. The list does not give their values.",
        "'WHAT A NO WOULD HAVE CAUGHT' UNDER THE GUARD. Section 5 asks for this number beside every 'not "
        "decided', and making 1 gives it for every difference that does not count at +m, null for the "
        "others. A table that prints it shows by its empty cells which differences counted. The order for "
        "the report forbids reading a difference as a finding. This list asks: print the number as the "
        "making gives it and say nothing of the empty cells. If the coordinator wants the column left out, "
        "that is a departure from section 5 and belongs in the report's own words.",
        "THE SENTENCE 'rows_disagree_in_sign' IS CARRIED UNDER THE GUARD in S1, S3 and S4 (A26: it 'stays "
        "carried under a word of the guard'). It speaks of the signs of differences between arms. The fixed "
        "reading gave it, so the report carries it in the protocol's words, names the differences where the "
        "key is true, and reads nothing from it.",
        "TWO THINGS THAT A26 ASKS OF THE REPORT AND THAT THE GUARD EMPTIES. Point 10 (whether the other "
        "reading of 'within' would say the sentence of S2x): under the guard neither reading says a sentence "
        "of S2x, and the report says that instead of working out a 'would have'. Point 7 (the differences at "
        "an edge): no word rests on a difference here, so only the list is owed; it may be empty, and it was "
        "not worked out in this step.",
        "THREE WORDINGS FOR ARM N. Protocol 2.8 and A16: 'tubes with so many more (or fewer) lumen voxels'. "
        "Addendum 2, section 3, the later fixed text: 'tubes with x % more (or fewer) class voxels than the "
        "eyes', x of the five fields that train N. The coordinator's record of 13:06 UTC and the order for "
        "this report: 'tubes with more vessel voxels'. The later fixed text holds, so the list asks for "
        "'tubes with 10.6 % more class voxels than the eyes' (gate: 0.1064; 0.1076 with field 7006), with "
        "'class voxel' said once in plain words. The order also forbids 'the eye model' of R against N; "
        "addendum 2 forbids 'anatomy' only. The list takes the stricter.",
        "THE HOLD AFTER PRINTING STANDS IN NO FILE. A25, point 2, asks that the report says the outcome of "
        "the coordinator's hold of the scores against the freeze after print_scores.py had run. The outcome "
        "(1,796 of 1,798 files; two logs that gained lines) stands in the order for this report alone: no "
        "file under three_d/exp1 written after 02:41 UTC holds it (DISCLOSURES item 25 does not). The report "
        "either cites a file that the coordinator writes for it, or says that it rests on the coordinator's "
        "statement.",
        "A DEPARTURE THAT THE DISCLOSURES DO NOT HOLD. reading/fixed.json, for_the_coordinator, point 9: the "
        "bound of 30 MB on reading/ was passed for moments while the reading was fixed (33,144 KB at 20:38 "
        "UTC, 30,828 KB at 20:49 UTC). DISCLOSURES.md has no item for it. The list asks the report to name "
        "it; an item 26 would be the coordinator's to add.",
        "ITEM 3 OF THE DISCLOSURES: ITS HEADING AND ITS BODY. The heading reads 'The first nine findings of "
        "the protocol's first reader reached its author late'. The body, the protocol (appendix A) and "
        "addendum 1 (its head) say that findings 1 to 7 and the statement of 8 reached the author in time "
        "and that findings 9 to 17 and the fix proposed for 8 came late. Items are not rewritten; the report "
        "tells it as the body has it.",
        "NO SCORE OF A VOLUME IS 'NO NUMBER'. By a count of this step on scores.json (39,984 numbers of a "
        "volume of the runs, 6,920 of the rules) none is NaN. The 'nan' of report_printed_0248.txt are names "
        "that a run does not have (the 2D references have no L, U and K3; a rule has only the names of its "
        "own number). The report makes the count itself and must not take the printed 'nan' for it.",
        "THE NUMBERS OF THE GUARD THAT NEED CARE. Z at 4,000 steps has the ratio 0.9505219084311427: trained "
        "out by 0.0005. R has 0.9473983504001829 at 2,000 steps and 0.9474119908786526 at 4,000: two numbers "
        "that agree to four decimals. H is 'trained out' at 2,000 steps (0.9619084625042319) and 'not "
        "trained out' at 4,000 (0.9441836482321644). No file says why a ratio is what it is; the report "
        "gives the numbers and offers no cause.",
        "THE SENTENCE ON THE 4.5 HOLDS A HALF THAT DOES NOT HOLD HERE. Addendum 1, A.10: \"Both sides are held "
        "to 'trained out' (4.2), so a difference is not how far each has come; the report says the 4.5 "
        "beside S5 and S4-K.\" In this run R is not trained out. The report says the 4.5 and does not repeat the "
        "first half as if it held.",
        "STAGE R: WHERE THE TEXTS ARE SILENT. They fix that stage R starts only after the freeze and reads "
        "the frozen weights and thresholds. They say which weights of R0 it reads when R0 was trained again "
        "(addendum 1, A.12) and do not say it for R (2,000 or 4,000 steps). Guard 1 holds 'for every "
        "reading', and R is not trained out at either step. R0 is 'trained out' at 2,000 steps. The report "
        "says that the texts are silent and designs nothing.",
        "WHAT THE GUARD'S TABLE LEAVES OUT. R0 and 2D-P have no entry at 4,000 steps: both were trained out "
        "at 2,000 and enter no row with an arm that was not (R0 enters no row at all; 2D-P is an arm of no "
        "row). Their twins of 4,000 steps have no scores, and the printed file shows them at 2,000 steps "
        "only.",
        "AN ORDER OF THE DISCLOSURES BY GRAVITY IS THE REPORT'S TO CHOOSE. A grouping that may help, not "
        "binding: reads of a test eye and what followed from them (items 1, 5, 9, 12, 13, 15); the reading "
        "and its two makings (19, 20, 21, 22, 23, 24, 25); the coordinator's own steps (11, 17, 18); the "
        "order of building (3, 4, 8, 14, 16); the machine (6, 7); wording faults (2, 10).",
        "THE LIST WAS WRITTEN FOR ONE STATE. Every obligation that depends on a word was written for 'not "
        "decided: not trained out' in all seven rows, with no cut, no call of seeds 3 and 4 and no step 11. "
        "The obligations that a pass, a fail, a plain 'not decided', a cut or five seeds would bring are not "
        "in it.",
    ],
    "not_done": [
        "No report was written and no table of the report was made: this step wrote the list alone.",
        "Not worked out, because they are the report's own: which differences lie at an edge (A26, point "
        "7), the share of each band of U, and the order of the disclosures by gravity.",
        "The 1,798 files that the freeze names were not held against their digests again by this step.",
        "Not read: harness/README.md but for a search, harness/DEPARTURES.md, gate/gate.json beyond its "
        "steps 7 and 9 and the names of its other keys, reading/records/SILENCES.md (the frozen list of 50 "
        "places) and CHANGED_BY_A26.md, the answers and cases of the made-up records, and the code of the two "
        "makings and of the harness.",
    ],
    "not_checked": [
        "The quotes from the order for this report stand in no file. They were held by eye against the task "
        "text, not by the script.",
        "That the list is complete rests on one reading of each text whole (the protocol, both addenda, "
        "COORDINATOR.md, FORMAT.md, reading/SILENCES.md, reading/README.md, DISCLOSURES.md and the named "
        "parts of fixed.json) and on a search of the fixed texts and the amendments for 'report', 'printed "
        "beside' and 'stands beside'. No second reader has held the list against the texts.",
        "The numbers that the script fills in (the table of the guard, the tubes a field, the runs of K, the "
        "room of the checks, the gate's count, the two scorers, the freeze) come straight from the files. "
        "The other numbers under 'In this run' were copied from prints of the files; a slip of the hand is "
        "possible there.",
        "making_1.json was read for its words, sentence names, guards, calls and the names of its "
        "differences. Its d_i, means and spreads were not held against scores.json.",
        "The count 'no score of a volume is no number' was made on scores.json alone, not on the second "
        "scorer's file.",
        "Whether the outcome of the coordinator's hold after printing is as stated (1,796 of 1,798) was not "
        "held here.",
        "The plain lines 'Asks' are this step's reading of the quoted words. Where a reading had to be "
        "chosen, the note for the coordinator says so; the choice is not the texts'.",
    ],
    "refused_by_a_safeguard": (
        "Nothing was refused by a tool or a safeguard. No file of the harness, the reading, the protocol or "
        "the gate was changed, and no Python file of the frozen folders was run."
    ),
}
