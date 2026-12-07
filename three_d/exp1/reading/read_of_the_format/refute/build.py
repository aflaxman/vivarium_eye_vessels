"""Write refute.json: what stands of the two reads of the format, finding by finding."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
READ = HERE.parent
EXP1 = READ.parents[1]

# reader, number, verdict, place in for_the_coordinator.md, changes a word, direction, reason
VERDICTS: list[tuple[str, int, str, str, bool, str, str]] = [
    (
        "letter",
        1,
        "stands",
        "a2",
        True,
        "the change is harder than the format as written (S4-K, the half that did not call: 'pass' becomes 'not decided')",
        "A.15 point 3 and addendum 2, section 4, point 4, can be read for the row or for the half; both examples worked again give the words the reader says.",
    ),
    (
        "letter",
        2,
        "stands",
        "b1",
        True,
        "against the text the format with the queue as built is the harder (the row stays 'not decided'); the change adds a sentence and moves no word",
        "read in run_queue.steps_of_the_three_seeds and trained_again: R is trained again as soon as any arm of a reading is late, and its seeds 3 and 4 are then made at 4,000 steps only.",
    ),
    (
        "letter",
        3,
        "stands in part",
        "d1",
        False,
        "no word of a row; a name is added",
        "addendum 2, section 3, names S4-K wiring; the format marks S4 alone. That it could change the word 'anatomy' falls: no key of the format says that word.",
    ),
    (
        "letter",
        4,
        "stands in part",
        "c8",
        False,
        "no word; a sentence beside a pass",
        "the sentence stands in the cell 'not decided', so the format's reading is the cell's; the other reading is worth naming. 'Taken the easier way' falls: the tie rule speaks of words.",
    ),
    (
        "letter",
        5,
        "stands",
        "d2",
        False,
        "no word; a name and the share of the largest run are added",
        "row S4-K, what follows: every sentence about K; S5 reads K2.",
    ),
    (
        "letter",
        6,
        "stands",
        "a4",
        True,
        "the change is harder than the format as written (a pass on two d_i becomes no test)",
        "protocol 12.7; FORMAT 2.2 lets two d_i count. The queue as built leaves no such record (read in run_queue.main and plan).",
    ),
    (
        "letter",
        7,
        "stands",
        "c7",
        False,
        "no word moves by the change; at an edge of 1e-6 the format as written can be the easier",
        "the two scorers agree to 1e-6; the sentence 'the tie rule does not choose' holds of the two files only. The harder reading (both scorers) is in no text and is not built.",
    ),
    (
        "letter",
        8,
        "stands",
        "c1",
        False,
        "no word moves; the format is the harder and does not say so",
        "the rows name only 'counts' for X less Z and the capillary rows. The reader's own example also counts at -0.05 and does not show the point; that of silences 6 does.",
    ),
    (
        "letter",
        9,
        "stands",
        "c2",
        False,
        "no word moves; the format is the harder and does not say so",
        "4.2 has 'a twin with 8,000 steps': of the late arm, or of every arm trained again. Guard 1 bears the reading taken.",
    ),
    (
        "letter",
        10,
        "stands in part",
        "c4",
        False,
        "no word; the other reading of 'within' is given for S2x",
        "first half stands. Second half (a seed without a number: the report cannot give both) falls: 12.7 leaves one reading.",
    ),
    (
        "letter",
        11,
        "stands",
        "d6",
        False,
        "no word; a name is added",
        "4.2 asks the twin of 2D-P; the rows S4-K and S5 do not carry its word.",
    ),
    (
        "letter",
        12,
        "stands",
        "d3",
        False,
        "no word; a name is added, the numbers are the report's",
        "addendum 1, A.13: every sentence about U.",
    ),
    (
        "letter",
        13,
        "stands",
        "c5",
        False,
        "no word; SILENCES 19 gets a sentence",
        "A.10 names two differences against 2D-P and one sentence on 'a sign against 2D-P'.",
    ),
    (
        "letter",
        14,
        "stands",
        "d5",
        False,
        "no word; a name is added",
        "A.9 has the sentence beside 'X less Z counts'; the format attaches it to a pass only.",
    ),
    (
        "letter",
        15,
        "stands",
        "b2",
        False,
        "the word of S2x after cut 3, neither harder nor easier; SILENCES 12 gets a sentence",
        "section 6 gives a reading whose arm has no twin 'trained out: not checked'; A.9 speaks of S3 alone. Nothing is cut in this run.",
    ),
    (
        "letter",
        16,
        "falls",
        "f1",
        False,
        "-",
        "guard 1 keeps a word back, not a note on numbers that 4.2 has the report give in any case; no text says 'not carried'.",
    ),
    (
        "silences",
        1,
        "stands",
        "a1",
        True,
        "the change is harder than the format as written (S4 and S5: 'pass' on five seeds becomes 'not decided', no call)",
        "both examples worked again: 'not decided' with 'fail' beside on three seeds, called, 'pass' on five, two_readings empty. Whether such a row calls is in no text: the harder reading is no call.",
    ),
    (
        "silences",
        2,
        "stands",
        "a2",
        True,
        "the change is harder than the format as written (S4-K, 'wiring: pass' becomes 'wiring: not decided')",
        "the same place as letter 1; the example worked again.",
    ),
    (
        "silences",
        3,
        "stands",
        "a3",
        True,
        "the change is harder than the format as written (S2: 'pass' on five seeds becomes 'not decided', no call)",
        "the example worked again. The words 'not read' stand in the cell 'not decided', so the text is two-way; the harder reading is no call.",
    ),
    (
        "silences",
        4,
        "stands",
        "a4",
        True,
        "the change is harder than the format as written",
        "the same place as letter 6.",
    ),
    (
        "silences",
        5,
        "stands",
        "b1",
        True,
        "against the text the format with the queue as built is the harder; the change adds a sentence",
        "the same place as letter 2. 'Not to be changed now (A25)' is narrower in the text: 'before the queue starts'.",
    ),
    (
        "silences",
        6,
        "stands",
        "c1",
        False,
        "no word moves; the format is the harder",
        "the same place as letter 8; its example (-0.07, -0.04, -0.013) shows it.",
    ),
    (
        "silences",
        7,
        "stands",
        "a1",
        False,
        "the word stays; the other word is given; with silences 1 such a row does not call",
        "2.8 reads one place at a time; the example worked again; a pair that also calls was built here (-0.02, -0.02, 0.005).",
    ),
    (
        "silences",
        8,
        "stands",
        "c4",
        False,
        "no word",
        "the same place as letter 10, first half.",
    ),
    (
        "silences",
        9,
        "stands",
        "d1 to d4",
        False,
        "no word; names are added",
        "four sentences that the texts attach to a reading; the fourth needs other words for H than S1's.",
    ),
    (
        "silences",
        10,
        "stands",
        "c9",
        False,
        "no word; a sentence on the sign against 2D-P can change",
        "A.10 has 'the same differences'; the format reads 2,000 steps on both sides whatever the row reads.",
    ),
    (
        "silences",
        11,
        "stands",
        "c7",
        False,
        "no word moves by the change",
        "the same place as letter 7.",
    ),
    (
        "silences",
        12,
        "stands",
        "c6",
        False,
        "no word on a real record; SILENCES 2 gets a sentence",
        "0.63 less 0.61 worked again: above 0.02 as floats and as binary values, equal as decimals.",
    ),
    (
        "silences",
        13,
        "stands",
        "e3",
        False,
        "no word; SILENCES 3 is reworded",
        "12.7: the tests take three (or five) runs; a comparison with a seed without a number has two.",
    ),
    (
        "silences",
        14,
        "stands",
        "b2",
        False,
        "the word of S2x after cut 3, neither harder nor easier",
        "the same place as letter 15.",
    ),
    (
        "silences",
        15,
        "stands",
        "e3",
        False,
        "no word; SILENCES 6, 17 and 20 are reworded",
        "each is decided by a sentence of the texts.",
    ),
]

STANDING = [
    "silences 1 | FORMAT 2.7 with 2.8; SILENCES 5, 10 | a row that is 'fail' by the other reading of a two-way place (or of within_ends and within_size together) does not call | S4, S5: 'pass' on five seeds becomes 'not decided' | harder than the format as written",
    "silences 7 | FORMAT 2.8 | the pair within_ends+within_size is listed where only both together change the word | S4: the word stays, 'fail' is given beside; with silences 1 no call | harder (no call)",
    "silences 2 | FORMAT 2.7, 2.6 (S4-K); SILENCES 11 (d) | a half that did not call keeps its word of three seeds only where five seeds give the same, else 'not decided' | S4-K: 'wiring: pass' (or 'depth: pass') on five seeds becomes 'not decided' | harder",
    "letter 1 | FORMAT 2.7 | the same place as silences 2, with the wording that the tie rule gives | S4-K, each half | harder",
    "silences 3 | FORMAT 2.7, 2.4 (S2); SILENCES 11 | H less R of a score that is 'not read: H is no ceiling' does not call | S2: 'pass' on five seeds becomes 'not decided' | harder",
    "silences 4 | FORMAT 2.2 | no test unless three d_i on three seeds or five on five (protocol 12.7) | any row: a pass on two d_i becomes no test | harder",
    "letter 6 | FORMAT 2.2 | the same place as silences 4 | any row | harder",
    "silences 5 | FORMAT 2.7, 1.6, 1.7; the queue | a sentence says that seeds 3 and 4 cannot be trained at the steps of the row; the coordinator decides on step 11 | rows read at 2,000 steps: stay 'not decided' | no word moves by the change; as built harder than the text",
    "letter 2 | FORMAT 2.7, 1.7 | the same place as silences 5 | rows read at 2,000 steps | no word moves",
    "silences 14 | FORMAT 2.5, 2.6 (S2x); SILENCES 12 | a sentence in SILENCES 12 | S2x after cut 3: 'no pass and no fail' where section 6 has 'trained out: not checked' | neither",
    "letter 15 | SILENCES 12 | the same place as silences 14 | S2x | neither",
    "silences 6 | FORMAT 2.4; SILENCES 11 (c) | SILENCES names the bound 0.02 and 'stays' of X less Z and of the capillary rows of S1 | none; fewer calls | the format is the harder; no change",
    "letter 8 | FORMAT 2.4; SILENCES 11 (c) | the same place as silences 6 | none | no change",
    "letter 9 | FORMAT 2.5 | SILENCES lists whose twin of 8,000 steps | none: 'not decided: not trained out' as written | the format is the harder; no change",
    "silences 8 | FORMAT 2.8, 2.9 | the other reading of 'within' is listed for S2x | none (a sentence of S2x) | neither",
    "letter 10 (first half) | FORMAT 2.8 | the same place as silences 8 | none | neither",
    "letter 13 | SILENCES 19 | names which difference against 2D-P has the sign | none (a sentence) | neither",
    "silences 12 | SILENCES 2 | names the third arithmetic | none on a real record | neither",
    "silences 11 | SILENCES 1 | replaces 'The tie rule does not choose.' | any word, within 1e-6 of an edge only | no change of the format; a harder reading (both scorers) is not built",
    "letter 7 | SILENCES 1 | the same place as silences 11 | any word at an edge | no change",
    "letter 4 (as a choice) | FORMAT 2.6, 2.9 (S4); SILENCES 14 | 'tubes teach more' wherever N counts above R, if the coordinator wants it | none (a sentence beside a pass) | neither",
    "silences 10 | FORMAT 2.4; SILENCES 8 | a comparison with 2D-P reads R as the row reads it, if the coordinator wants it; SILENCES 8 says that a sentence depends on it | none (the sentence on the sign) | neither",
    "letter 3 (the name) | FORMAT 2.9, 1.7 | S4-K.wiring.words_by_the_gate | none (N is named as tubes with x % more class voxels) | neither",
    "letter 5 | FORMAT 2.9, 2.6 (S5) | S5.on_about_32_vessels_of_two_eyes and the share of the largest run | none | neither",
    "letter 12 | FORMAT 2.9, 1.7 | U.what_it_is_made_of_and_the_share_of_each_band | none | neither",
    "silences 9 | FORMAT 2.9, 1.7 | the three names above and S2.rules_were_set_in_the_held_family | none | neither",
    "letter 14 | FORMAT 2.9 | S3.X_less_Z_counts.X_was_taught_a_hard_physics | none | neither",
    "letter 11 | FORMAT 2.9 | 2D-P_is_not_trained_out | none | neither",
    "silences 13 | SILENCES 3 | 'not a silence': protocol 12.7 decides | none | no change of the format",
    "silences 15 | SILENCES 6 (a), 17, 20 | 'not a silence' in each | none | no change of the format",
]

FALLEN = [
    "letter 16, whole: guard 1 keeps a word back, not a note on numbers that 4.2 has the report give in any case; no text says 'not carried'.",
    "letter 10, second half: protocol 12.7 leaves one reading for a seed without a number, so no second word is owed.",
    "letter 3, 'it can change the word anatomy': no key of the format says that word; the gate decides it.",
    "letter 4, 'a silence taken the easier way': the tie rule speaks of words, and the word is 'pass' either way.",
    "letter 8, its example: X less Z = -0.10, -0.06, -0.04 also counts at -0.05 and is decided with or without 'stays'.",
    "the silences reader's 'as the text' for the twin of 8,000 steps (no numbered finding): 4.2 can be read both ways.",
    "silences 5, 'not to be changed now (A25)': the amendment's sentence goes on 'before the queue starts'.",
    "silences 9, fourth sentence, as a copy of S1's: H's own thresholds are set in the held family; the name stands, the words differ.",
]

TWENTY = [
    "1 which scorer: stands as taken; 'the tie rule does not choose' holds of the two files only; example found at an edge of 1e-6 (0.0200004 against 0.0199996)",
    "2 arithmetic: stands as taken; a third reading exists (binary values); a word depends on it at an exact tie only (0.63 less 0.61)",
    "3 no number in one seed: the text decides: 'The tests of section 5 take three (or five) runs of an arm.' (protocol 12.7); as taken",
    "4 ends of 'within': stands as taken on three seeds; with 5 it can hide a fail that then calls (-0.02, -0.02, 0.005); not given for S2x",
    "5 size of 'within': stands as taken on three seeds; for the call the other reading is the harder (S4: -0.019, -0.019, 0.002, then U 0.03, 0.03 on seeds 3 and 4: 'pass')",
    "6 what a 'no' would have caught: (a) the text decides (the test \"counts\"); (b) no word depends on it: shown (the number enters no rule of 2.6, 2.7, 2.9)",
    "7 rows disagree in sign: no word depends on it: shown; wide against capillary is a third reading not named",
    "8 2D-P where not trained out: no word depends on it: shown; an example was found in which a sentence does (R late, K2 +0.03, -0.01, +0.02)",
    "9 fail of S2 without a ceiling: stands as taken; for the call the other reading is the harder (H less R -0.012, 0.008, 0.040 calls and S2 can pass on five seeds)",
    "10 fail of S5 in K2: stands as taken on three seeds; for the call the other reading is the harder (K2 without the largest -0.02, 0.01, 0.04; P.lumen 0.03, 0.03 on seeds 3 and 4: 'pass')",
    "11 when seeds are called: (a), (b), (c), (e) stand as taken; (d) the other reading is the harder for a half that did not call (wiring 0.03, 0.035, 0.04, then 0.08, 0.08); (c) hides a bound of the format's own",
    "12 a cut arm and the guard: for S3 the text decides ('A fail stands without X.'); for S2x section 6 gives 'trained out: not checked'",
    "13 'nothing to learn': no word depends on it: shown",
    "14 'N counts above R': stands as taken for the margin; where it is said, the other reading is the careful one (L 0.03 three times, U -0.03 three times: 'pass' and no sentence)",
    "15 'holds with the first thresholds': stands as taken",
    "16 halves of S4-K and the guards: stands as taken (by the row, the harder); the call and five seeds are not treated",
    "17 seeds of Z cut, and X cut: the text decides: 'seeds 1 and 2 of Z (S3 is then \"not decided\")' (protocol 6); as taken",
    "18 five-seed numbers beside: stands as taken; for the report",
    "19 sign against 2D-P: stands as taken; which difference has the sign is not listed",
    "20 rate e in L and in U: the text decides (addendum 2, 6.3), as the file says",
]

NOT_LISTED = [
    "whether a row that is 'not decided' by the reading taken and 'fail' by the other reading of a place of 2.8 calls seeds 3 and 4: calls / does not; harder: does not (a1)",
    "two places of 2.8 read the other way together: listed / not; the tie rule's second sentence asks both words (a1)",
    "S4-K on five seeds: the row is one reading / a half is one; harder: the harder word half by half (a2)",
    "a score of S2 that is 'not read: H is no ceiling': its H less R calls / does not; harder: does not (a3)",
    "a comparison with two d_i (a run missing): tests run / no test; protocol 12.7 decides: no test (a4)",
    "seeds 3 and 4 for a row at 2,000 steps whose arm was trained again: steps mixed / the row is not read on five seeds; taken: not read; the queue makes them at 4,000 only (b1)",
    "S2x with X cut and no twin: 'trained out: not checked' (section 6) / 'no pass and no fail'; no hoped-for word (b2)",
    "'stays' and 'counts at -m' as decided for X less Z and the capillary rows of S1: decided only when it counts / also when it stays; harder: also when it stays, as taken (c1)",
    "whose twin of 8,000 steps: the late arm's / every arm's that was trained again; harder: every arm's, as taken (c2)",
    "'within' for the sentence of S2x: the other reading is not given; no hoped-for word (c4)",
    "which difference against 2D-P has the sign: the main scans / also R in its own family; no hoped-for word (c5)",
    "exact arithmetic on binary values: a third reading; none is the harder as a rule (c6)",
    "a test that holds by both scorers' numbers: a third reading, harder for every word, in no text and not built (c7)",
    "where 'tubes teach more' is said: the cell 'not decided' / wherever N counts above R; the tie rule does not choose (c8)",
    "which runs a comparison with 2D-P reads: 2,000 steps on both sides / R as the row reads it (c9)",
    "which guard word comes first; a row that called while step 11 ran for another row only: neither is a hoped-for word (c10)",
]

FOR_THE_COORDINATOR = [
    "Decide a1 to a4 before the reading is fixed. Each lets a pass be earned where the harder reading gives none; each needs one or two sentences in FORMAT 2.7 or 2.2 and one made-up case; no case tries a1, a3 or a4 and a2 is met on three seeds only (52 cases when the readers read; 64 in cases.json at 13:50 UTC, the eleven new ones calling in S1, S2, S3, S4-K and S5), and no answer by construction changes by them.",
    "a1 first: decide for each of the four places of 2.8 whether the other reading is equally the text's. Where it is, the row must not call; where it is not, the place leaves 2.8.",
    "a2 needs the coordinator's word: the row S4-K as one reading, a half as one, or the harder word half by half (what the tie rule gives).",
    "b1 is the harness's and the coordinator's: with the queue as built, a row read at 2,000 steps cannot be read on five seeds once R was trained again. Decide whether step 11 gives such an arm seeds 3 and 4 at 2,000 steps or is not started for such a row.",
    "Sections c to e change words of SILENCES.md and names of FORMAT 2.9; the answers by construction list no sentences, so a new name changes what both makings give and no answer.",
    "The word 'anatomy' is guarded by no making; the gate has said 'not matched', so the report names N as tubes with x % more class voxels beside S4 and beside the wiring half of S4-K.",
    "Every point about a cut is a rule to state, not a danger of this run: no budget file stood at the start.",
    "Every change of FORMAT.md changes names or rules that both makings share; the makers work from the file as it stands (SHA-256 fabc172d...948edf).",
]

NOT_CHECKED = [
    "FORMAT.md part 1 against the code line by line; scores_second.py and train.py; the line numbers but eleven.",
    "make_records.py, write_cases.py, test_records.py, conftest.py and work.py of the records; 49 of the 52 answers by construction against the texts; the eleven cases added at 13:48 UTC but for their words, calls and four reasons; WORKED.md whole.",
    "The letter's tables of 159 places and 38 sentences: their quotes were searched (all found); their verdicts were not made again, but for the findings.",
    "Of the protocol: sections 1 to 3.5, 3.7, 7 to 11, 12.1 to 12.6, 12.8 and the appendix but A.3 were not read here. Of addendum 1: A.11, A.12, parts B, D, F, G and E.1 to E.3. Of addendum 2: 1.2, 1.3, 1.6 to 1.8, 5, 6.4 to 6.7, 7, 8 and appendix A.",
    "Of COORDINATOR.md only A15, A16, A18, A19, A21 to A25 and the record of 13:06 UTC; of harness/DEPARTURES.md only points 56 to 70; of harness/README.md only sections 8 and 9.",
    "The proposed words were tried on no making and on no made-up record; no record was written here.",
    "caught_nine_in_ten was not called.",
    "Whether more places than the pair within_ends and within_size can change a word only together.",
]

NOBODY_HAS_READ = [
    "FORMAT.md, part 1, line by line against the code; scores_second.py and train.py; most cited line numbers.",
    "The records' own code (make_records.py, write_cases.py, test_records.py, conftest.py, answers/work.py), 49 of the first 52 answers against the texts, and the cases added at 13:48 UTC.",
    "Protocol sections 2, 3.1 to 3.4, 3.7 and 7 to 11; addendum 1 parts B and F (G once, by one reader); addendum 2 sections 5, 7 and 8.1 to 8.8 (once, by one reader).",
    "The two makings and their comparison; any record of the queue; any file of a test eye.",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    titles: dict[tuple[str, int], str] = {}
    for reader, name in (("letter", "letter.json"), ("silences", "silences.json")):
        for one in json.loads((READ / name).read_text())["findings"]:
            titles[(reader, one["number"])] = one["title"]
    quotes = json.loads((HERE / "quotes_checked.json").read_text())
    mine = json.loads((HERE / "my_quotes_checked.json").read_text())
    findings = [
        {
            "reader": reader,
            "number": number,
            "title": titles[(reader, number)],
            "verdict": verdict,
            "in_for_the_coordinator": place,
            "changes_a_word": word,
            "direction": direction,
            "why": why,
        }
        for reader, number, verdict, place, word, direction, why in VERDICTS
    ]
    stand = [one for one in findings if one["verdict"] != "falls"]
    result: dict[str, Any] = {
        "written": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "result_file": str(READ / "refute.json"),
        "file_for_the_coordinator": str(READ / "for_the_coordinator.md"),
        "the_tie_rule": {
            "file": "addendum 2",
            "section": "head, 'How a choice was made'",
            "words": mine["rows"][0]["words"],
        },
        "files_read_sha256": {
            str(path.relative_to(EXP1)): sha(path)
            for path in (
                EXP1 / "protocol" / "protocol.md",
                EXP1 / "protocol" / "addendum_1.md",
                EXP1 / "protocol" / "addendum_2.md",
                EXP1 / "COORDINATOR.md",
                EXP1 / "harness" / "DEPARTURES.md",
                EXP1 / "harness" / "README.md",
                EXP1 / "harness" / "run_queue.py",
                EXP1 / "harness" / "places.py",
                EXP1 / "reading" / "records" / "FORMAT.md",
                EXP1 / "reading" / "records" / "SILENCES.md",
                READ / "letter.json",
                READ / "silences.json",
            )
        },
        "in_three_sentences": (
            "Of 31 findings 30 stand whole or in the main and one falls; every one of the 649 "
            "quotes of the two reads is in its file and none is turned round by a later text. "
            "Four matters let a pass be earned more easily than the harder reading allows, all "
            "about seeds 3 and 4 or the number of d_i: a row that is 'fail' by the other reading "
            "of a two-way place calls and can end as 'pass' (S4, S5), the half of S4-K that did "
            "not call takes its word from five seeds, a score of S2 that is 'not read' calls, and "
            "the tests run on two d_i; no made-up case tries the first, third or fourth, and the second is met on three seeds only. One more "
            "is the queue's: an arm that was trained again gets its seeds 3 and 4 at 4,000 steps "
            "only, so a row read at 2,000 steps can call them and never read them."
        ),
        "findings_read": len(findings),
        "findings_that_stand": len(stand),
        "findings_that_stand_and_change_a_word": sum(one["changes_a_word"] for one in stand),
        "findings": findings,
        "standing": STANDING,
        "fallen": FALLEN,
        "the_twenty_silences": TWENTY,
        "silences_not_listed": NOT_LISTED,
        "quotes": {
            "of_the_two_reads": quotes["checked"],
            "found_as_they_stand": quotes["exact"],
            "found_without_the_marks_of_the_page": quotes["unmarked"],
            "of_this_read": mine["quotes"],
            "of_this_read_not_in_the_file": len(mine["not_in_the_file"]),
        },
        "quotes_that_were_not_in_the_text": [
            f"{row['where']}: {row['words'][:200]}" for row in quotes["not_found"]
        ],
        "quotes_narrower_than_used": [
            "silences 3: '(3) S2 is read only where H beats the best rule.' (addendum 1, A.8) is a reader's proposal as retold; the next sentences answer it with the 'not read' of section 5, so the finding keeps its ground.",
            "silences 5: 'THE HARNESS STAYS AS IT WAS CHECKED.' (COORDINATOR, A25, point 1) goes on 'Nothing is changed in it before the queue starts'.",
        ],
        "where_the_two_readers_differ": [
            "Whether any of the twenty takes the easier way: the examples bear out the silences reader (5, 10, 9, 11 (d) in what follows).",
            "Silence 3: protocol 12.7 bears out the silences reader (no second word is owed).",
            "The twin of 8,000 steps: 4.2 can be read both ways, as the letter says.",
            "S4-K on five seeds: both find it; the tie rule gives the letter's wording (the harder word half by half).",
            "Silence 14: the cell bears out the silences reader; the letter's other reading is worth naming.",
        ],
        "made_up_cases": {
            "cases_that_called_seeds_among_the_52": [
                "S4_calls_seeds",
                "S4_five_seeds_pass",
                "S4_five_seeds_not_decided",
                "edge_mean_twice_sd",
            ],
            "to_add": [
                "S4_within_size_does_not_call",
                "S5_fail_K2_first_form_does_not_call",
                "S4_within_both_places",
                "S4K half that did not call, on five seeds, in both directions",
                "S2_not_read_does_not_call",
                "edge_run_missing_two_seeds",
                "S4_calls_and_R_was_trained_again",
                "S2x_within_ends",
            ],
            "answers_that_change": "none by a1 to a4, b1 and b2 (looked up in the 63 answers of 13:50 UTC); the answers list no sentences, so the names of section d change no answer",
            "the_records_moved": "52 cases when the two readers read and when this read began; cases were added at 13:48 UTC (64 in cases.json, 63 answers at 13:50 UTC); FORMAT.md and SILENCES.md kept their digests",
            "of_the_new_cases": "S4K_depth_calls_seeds says in its reason 'The wiring half passes and stands.': which reads like the half as a reading, where FORMAT 2.7 as written reads the row; on three seeds the two give the same word",
        },
        "worked_examples": str(HERE / "worked.json"),
        "for_the_coordinator": FOR_THE_COORDINATOR,
        "not_checked": NOT_CHECKED,
        "what_nobody_in_this_side_run_has_read": NOBODY_HAS_READ,
        "refused_by_a_safeguard": "nothing",
        "files": [
            str(READ / "for_the_coordinator.md"),
            str(HERE / "check_quotes.py"),
            str(HERE / "quotes_checked.json"),
            str(HERE / "worked.py"),
            str(HERE / "worked.json"),
            str(HERE / "check_my_quotes.py"),
            str(HERE / "my_quotes_checked.json"),
            str(HERE / "build.py"),
        ],
    }
    (READ / "refute.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(result["written"], result["findings_read"], result["findings_that_stand"])
    print(result["findings_that_stand_and_change_a_word"], len(STANDING), len(TWENTY))
    print(len(result["quotes_that_were_not_in_the_text"]))


if __name__ == "__main__":
    main()
