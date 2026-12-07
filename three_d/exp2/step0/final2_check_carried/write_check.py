"""Write check.json of the reading 'is every finding carried as ruled, and did nothing else change'.

Run with /opt/vev/bin/python -I -B. It reads the two texts, the three files of rulings, the
difference and the named changes of final2, takes their digests again, reads the clock, the free
disk and the size of the step's folder, and writes one file: check.json beside itself. It builds
nothing of the step and writes nowhere else.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEP = HERE.parent
OLD = STEP / "final" / "text_of_step_0.md"
NEW = STEP / "final2" / "text_of_step_0.md"
SHA_OLD = "ab5621cad6a14e7f58e21568000c1698e18df04a16a990601843b566d59efa38"
SHA_NEW = "f8149eca02701dcbaafec2dc03563894efdc62fe1984e68a094d38f5ac5b3316"
RULINGS = {
    "RULINGS_OF_THE_COORDINATOR_0959.md": "c690e0731ee76158a53f06f8c79800237aec40506fc3a25138dc233b08da423e",
    "RULINGS_OF_THE_COORDINATOR_1045.md": "611eaa8db625f4c7c82b6347ba12cf9cc2b8eccafff24c309b21855ce7205bbb",
    "RULINGS_OF_THE_COORDINATOR_1207.md": "dac092721eb98560a84dde129767922bae3847cca1d020204137a329a7a56fc2",
}
WORD_OF_1134 = "3903e29a2618f5641702688f44af60cb945f0913156a5b17de8f952e856e7baa"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def j(*parts: str) -> str:
    return " ".join(parts)


# ---------------------------------------------------------------------------------------------
# what is taken again by this command, so that the file says what holds when it is written
# ---------------------------------------------------------------------------------------------
now = time.gmtime()
written_utc = time.strftime("%Y-%m-%dT%H:%M:%SZ", now)
assert sha(OLD) == SHA_OLD, "the text that the two checks read has another digest"
sha_new = sha(NEW)
assert sha_new == SHA_NEW, "the mended text has another digest than the one I read"
for name, digest in RULINGS.items():
    assert sha(STEP / name) == digest, name
assert sha(STEP / "COORDINATOR_ON_THE_APPLY_STAGE_1134.md") == WORD_OF_1134
new_text = NEW.read_text()
old_text = OLD.read_text()

plain = subprocess.run(["diff", str(OLD), str(NEW)], capture_output=True, text=True).stdout
went = sum(1 for line in plain.split("\n") if line.startswith("< "))
came = sum(1 for line in plain.split("\n") if line.startswith("> "))
went += sum(1 for line in plain.split("\n") if line == "<")
came += sum(1 for line in plain.split("\n") if line == ">")
unified = subprocess.run(["diff", "-u", str(OLD), str(NEW)], capture_output=True, text=True).stdout
mine = unified.split("\n")[2:]
theirs = (STEP / "final2" / "difference.txt").read_text().split("\n")[2:]
same_difference = mine == theirs
hunks = sum(1 for line in mine if line.startswith("@@"))
assert (went, came, hunks, same_difference) == (151, 382, 54, True), (went, came, hunks)

changes = json.loads((STEP / "final2" / "changes.json").read_text())
filled = json.loads((STEP / "final2" / "filled_in.json").read_text())
made = old_text
for change in changes:
    new_words = change["new"]
    for key, value in filled.items():
        new_words = new_words.replace("@@" + key + "@@", value)
    assert made.count(change["old"]) == 1, change["number"]
    made = made.replace(change["old"], new_words)
changes_give_the_text = made == new_text
assert changes_give_the_text and len(changes) == 103

free_gb = shutil.disk_usage(STEP).free / 1e9
folder_bytes = 0
for root, folders, files in os.walk(STEP):
    if root == str(STEP) and "final2_check_builder" in folders:
        folders.remove("final2_check_builder")  # the other reader's folder is not opened
    for name in files:
        folder_bytes += os.path.getsize(os.path.join(root, name))
record = json.loads((STEP / "final2" / "apply.json").read_text())
fitted = sum(1 for entry in record["findings"] if entry["taken"] == "fitted")
assert len(record["findings"]) == 30 and len(record["followed_through"]) == 32

# ---------------------------------------------------------------------------------------------
# the words that a named change would put, each held against the text: old words stand once
# ---------------------------------------------------------------------------------------------
W1 = {
    "old": "Of what a scorer gives, only the names of point 3 are written, and they are written into",
    "new": "Of what a scorer gives, only the names listed below are written, and they are written into",
}
W2 = {
    "old": "scorers, but for the score without a threshold, which the first scorer alone has (6.2).",
    "new": "scorers, but for the means and the score without a threshold, which the first scorer alone has\n(6.2).",
}
W3A = {
    "old": "    more for every process that ran after the third call (ruling 25; 11.2).",
    "new": j(
        "    more for every process that ran after the third call, and searches what those processes\n"
        "    printed (`opened/<name>.out`) for the names of the scores, by the rule of the test of\n"
        "    point 15 (ruling 25; 11.2).",
    ),
}
W3B = {
    "old": "after the third call, and the result says what it found. What else can only show after the",
    "new": (
        "after the third call, and searches what they printed for the names of the scores as the gate\n"
        "does at point 11; the result says what it found. What else can only show after the"
    ),
}
W3C = {
    "old": "  process that ran after the third call (11.2);",
    "new": "  process that ran after the third call, and when it searched what they printed (11.2);",
}
W4A = {
    "old": (
        "threshold for L: this row and no other, and the two forms above, which are those of\n"
        "the spreads of a move (decided since: 14.1). A volume whose score is no number is left out and"
    ),
    "new": (
        "threshold for L *(proposal: this row and no other)*. The two forms above are those of the\n"
        "spreads of a move (ruling 30). A volume whose score is no number is left out and"
    ),
}
W4B = {
    "old": (
        "In two places the second rulings left room, and the text took one reading: for which scores the\n"
        'spreads at the two ends are written (U and L in the row "all", each at its own threshold of\n'
        "that end), and how the two spreads are formed. Both are decided since and wait no longer: the\n"
        "coordinator confirmed them in writing (`COORDINATOR_ON_THE_APPLY_STAGE_1134.md`, point 1, which\n"
        "stands beside this text), and ruling 30 has the forms said with n - 1 and with the pooling, as\n"
        "6.5 now says them."
    ),
    "new": (
        "In two places the second rulings left room, and the text took one reading. How the two spreads\n"
        "are formed is decided since: ruling 30 has the forms said with n - 1 and with the pooling, as\n"
        "6.5 says them. For which scores the spreads at the two ends are written is still this text's\n"
        "reading, and it stands until the coordinator changes it before the text is fixed (ruling 17;\n"
        '6.5): U and L in the row "all", each at its own threshold of that end, no other row, no band\n'
        "and no other score."
    ),
}
BACK_42 = {"old": changes[41]["new"], "new": changes[41]["old"]}
BACK_43 = {"old": changes[42]["new"], "new": changes[42]["old"]}
assert changes[41]["label"] == "closed-to-whoever-and-where-g-and-r-come-from"
assert changes[42]["label"] == "quote-with-its-mark-of-omission"
for words in (BACK_42, BACK_43):
    assert new_text.count(words["old"]) == 1 and old_text.count(words["new"]) == 1
for words in (W1, W2, W3A, W3B, W3C, W4A, W4B):
    assert new_text.count(words["old"]) == 1, words["old"][:60]
    assert words["old"] != words["new"]
    assert all(len(line) <= 96 for line in words["new"].split("\n")), words["new"]

# ---------------------------------------------------------------------------------------------
# the thirty findings
# ---------------------------------------------------------------------------------------------
T = "final2/text_of_step_0.md"
carried = [
    {
        "check": "rulings-check",
        "finding": 1,
        "carried": "yes",
        "taken": "as ruling 23 decides",
        "where": j(
            "9.2, lines 1395 to 1398: the check's words, with builder 15's 'nor a program that is not the",
            "step's'. Section 13, point 14, lines 1930 to 1937: the check's words, word for word. Then the",
            "coordinator's part as ruling 23 gives it (1937 to 1945). The mark with the kept weights: 6.3",
            "(946 to 947), 9.4 (1468 to 1474), the table of 2.3 (325), the row of the runs in 9.1 (1364),",
            "'After the step' of section 13 (1968 to 1970). The old words 'that nobody has opened them'",
            "and 'That nobody opens the sealed scores' stand nowhere any more. 0.2 (83 to 84), 6.5 (1017",
            "to 1019) and the row of sealed/ in 9.1 (1365) still say 'opened by nobody': there the text",
            "says what the seal is, in the words of ruling 1; the check did not ask to change them, and",
            "the result no longer claims it.",
        ),
        "what_is_missing": "",
    },
    {
        "check": "rulings-check",
        "finding": 2,
        "carried": "yes",
        "taken": "with the check's words; one wording with builder 22",
        "where": j(
            "4.4 (721 to 724), section 1 (232 to 234), 9.4 (1442 to 1443). No place still says 'the",
            "number under two names' or 'its inner number'. 4.4 (733 to 737) and the test of 11.1 (1669)",
            "already spoke of two names and stay true.",
        ),
        "what_is_missing": "",
    },
    {
        "check": "rulings-check",
        "finding": 3,
        "carried": "yes",
        "taken": "with the check's words",
        "where": "11.2, point 12 (1775 to 1778); the test of 11.1 (1685 to 1688).",
        "what_is_missing": "",
    },
    {
        "check": "rulings-check",
        "finding": 4,
        "carried": "yes",
        "taken": "as ruling 30 decides; one wording with builder 14",
        "where": j(
            "9.1, the row of what was written before the step was built (1349): the three names of the",
            "check, the third file of rulings, final2/, 'and every other file of the step's folder that",
            "is older than text_of_step_0.sha256'. Nothing is moved out of the folder. The folders of the",
            "two readings of ruling 33 fall under those last words.",
        ),
        "what_is_missing": "",
    },
    {
        "check": "rulings-check",
        "finding": 5,
        "carried": "yes",
        "taken": "as ruling 25 decides: the first of the check's two wordings, with 'third' for 'second'",
        "where": j(
            "11.2, second paragraph (1712 to 1716); 11.1, point 14 (1653 to 1655); 9.2 (1382 to 1383);",
            "11.3, step 12 (1818).",
        ),
        "what_is_missing": "",
    },
    {
        "check": "rulings-check",
        "finding": 6,
        "carried": "yes",
        "taken": "as ruling 31 decides",
        "where": j(
            "The fixed sentence of 5.2 (828 to 830) and 3.3 (521 to 522). The table of 5.2 (819) still",
            "names way (a) 'the like of the prototype fields' without the clause; neither the check nor",
            "ruling 31 names that row, and 3.3 now gives the words their limit.",
        ),
        "what_is_missing": "",
    },
    {
        "check": "rulings-check",
        "finding": 7,
        "carried": "yes",
        "taken": "with the check's words",
        "where": j(
            "(a) 10.4 (1583 to 1585): GB of 10^9 bytes, 'the unit of the floor', read by shutil.disk_usage",
            "as places.free_gb of 3D-1 reads it (its line 595, read). (b) 7.2 (1175): the quote has '[...]';",
            "the judged design has '(V, Q-4)' at that place (its line 247, read). (c) 7.1 (1132 to 1134);",
            "the package note has 0.848 and neither 26.7 nor 0.79 (searched). (d) 7.1 (1131 to 1132) and",
            "row 21 of the table of 0.4 (196). The word 'brief' stands nowhere in the text.",
        ),
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 1,
        "carried": "yes",
        "taken": "fitted, and the record says so",
        "where": j(
            "6.5: the spread of a move (1034 to 1037), the fifteen steps 'taken with n - 1' and the file",
            "that says its forms (1041 to 1045), S over D (1052 to 1055), the file of the spreads says its",
            "forms (1062). 8.2 (1309 to 1310). 9.1 (1366). D is worded as the sum over the eyes of one",
            "less than the scans with a score, 'twelve where every scan has one': that is the check's",
            "meaning, whose 0.87 is the root of 3 over 4.",
        ),
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 2,
        "carried": "in part",
        "taken": "fitted, and the record says so",
        "where": j(
            "6.2 (899 to 908): the check's words and its list, with one sentence added on what else the",
            "byte copy writes (true: I read its main). 6.5 (1009 to 1010). The table of 2.3 (326). The",
            "test of 11.1 (1670).",
        ),
        "what_is_missing": j(
            "One clause of an unchanged sentence four lines above the list: 6.2 (896) still says 'only the",
            "names of point 3 are written'. Point 3 does not name the counts of the bands (`.positives`);",
            "the list does. New finding 2 has the words.",
        ),
    },
    {
        "check": "builder",
        "finding": 3,
        "carried": "yes",
        "taken": "as ruling 24 decides",
        "where": j(
            "11.1, point 10 (1632 to 1640), with one clause added on the folders; 6.2, Twice (919 to 923);",
            "the role look (338); 2.4 (357 to 359); 10.1 (1498). The arguments are those of the byte copy's",
            "main (its lines 423 to 433, read). One unchanged sentence of 6.5 now asks for more than the",
            "byte copy gives: new finding 3.",
        ),
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 4,
        "carried": "yes",
        "taken": "fitted: the third call also holds point 10 (14.1, point 2)",
        "where": j(
            "11.2 (1703 to 1710); 11.3, steps 8 and 9 (1811 to 1813); 11.1, point 12 (1649 to 1651); the row",
            "of the gate in 9.1 (1362); point 14 (1792 to 1796). No place still says 'twice' of the calls.",
        ),
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 5,
        "carried": "yes",
        "taken": "fitted: how the digest reaches the record; the first tie is read against the rehearsal",
        "where": j(
            "11.1, point 2 (1603 to 1607) and point 11 (1643 to 1648); 6.4 (997 to 999); 6.5 (1041 to",
            "1045); the role moves (339); the table of 2.3, train.py (325); 10.4 (1581 to 1582); 9.1",
            "(1366); 9.2 (1380 to 1381); 11.3, step 11 (1816).",
        ),
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 6,
        "carried": "yes",
        "taken": "fitted in (2) and (3), and the record says so",
        "where": j(
            "(1) 11.1 (1697 to 1698), 11.2, point 5 (1736 to 1737), 11.3, step 2 (1802 to 1803), a row in",
            "9.1 (1352). (2) 10.3 (1544 to 1547), the head (35 to 39), 11.2, point 14 (1792 to 1793), the",
            "row of LOG.md in 9.1 (1370). (3) 11.1, point 2 (1606 to 1607), 11.2, point 11 (1758 to 1761),",
            "9.1 (1369). (4) 11.2, point 10 (1753 to 1755), a test in 11.1 (1661). (5) the table of 2.3",
            "(327), 4.2 (627 to 630 and 640 to 641), 11.2, point 6 (1738 to 1740).",
        ),
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 7,
        "carried": "yes",
        "taken": "fitted twice, and the record says so",
        "where": j(
            "11.1, point 3 (1612 to 1617); the table of 2.3 (324). 'Hold by digest' stands for the check's",
            "'name'; the cache of real data is named as the guard of 3D-1 has it (places.py, line 619,",
            "read). The list that ruling 27 asks for stands in the record: 61 files (6 and 43 of 2.2, 5",
            "and 4 of 2.3, 3 of 2.5). I held it: each is a file, none lies in a closed folder, and each",
            "has its digest in those sections.",
        ),
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 8,
        "carried": "yes",
        "taken": "with the check's words, and one sentence added ('none yet')",
        "where": "9.2 (1403 to 1406).",
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 9,
        "carried": "yes",
        "taken": "with the check's words",
        "where": "6.2 (935 to 937).",
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 10,
        "carried": "yes",
        "taken": "fitted: the runner also reads the script whose SHA-256 it takes",
        "where": j(
            "2.3: the roles (331, 335 to 336) and below them (343 to 346); 2.4 (356 to 363); 11.1, first",
            "paragraph and points 1 and 15 (1591 to 1595, 1656 to 1658); 14.2, point 2 (2038 to 2040). The",
            "table has six roles. No place counts five: 'the five other roles' of 14.2 are the six less",
            "`copy`.",
        ),
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 11,
        "carried": "yes",
        "taken": "fitted: the peak of run A; the line MemAvailable; held at the third call",
        "where": "11.2, point 11 (1761 to 1765) and point 14 (1794 to 1796); row 29 of the table of 0.4.",
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 12,
        "carried": "yes",
        "taken": "fitted: one place more, which 6.2 already had (14.1, point 6)",
        "where": "The test of 11.1 (1671 to 1675).",
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 13,
        "carried": "yes",
        "taken": "with the check's words",
        "where": "7.4 (1236).",
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 14,
        "carried": "yes",
        "taken": "as ruling 30 decides; one wording with rulings-check 4",
        "where": j(
            "9.1: the row of what was written before (1349) and three new rows (1352, 1354, 1358); 3.3",
            "(538) and 3.4 (551) name `scratch/`; 10.4 counts it (1568 to 1572).",
        ),
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 15,
        "carried": "yes",
        "taken": "as ruling 23 decides; one wording with rulings-check 1",
        "where": "Section 13, point 14 (1932 to 1945); 9.2 (1397 to 1398).",
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 16,
        "carried": "yes",
        "taken": "with the check's words",
        "where": "6.5 (1032 to 1034). No place forms a move, a spread or m from the second scorer.",
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 17,
        "carried": "yes",
        "taken": "with the check's words",
        "where": j(
            "7.2 (1204 to 1205); the test of 11.1 (1664 to 1665). Worked out again: 0.0231 and 0.0432.",
        ),
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 18,
        "carried": "yes",
        "taken": "with the check's words",
        "where": j(
            "6.3 (943 to 946); 6.4, run C (967) and the logs of A and B (979 to 980); 10.3 (1535 to 1536);",
            "the table of 2.3, train.py, on both sides (325); 9.1 (1363 to 1364); 11.1, point 12 (1649).",
        ),
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 19,
        "carried": "yes",
        "taken": "with the check's words",
        "where": j(
            "5.2 (810 to 811) and the sentence on the pair (833 to 835). The check's words carry no mark",
            "of a proposal, and the first sentence has lost its mark; 14.2 (2032 to 2034) says that it",
            "is decided, and the sentence on the pair keeps its mark (14.2, point 7).",
        ),
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 20,
        "carried": "yes",
        "taken": "with the check's words; followed through in three places",
        "where": j(
            "11.1, point 3 (1617 to 1619); the table of 2.3 (324); 3.3 (542); below the roles (343 to",
            "344). The eight numbers are the eight of 3.2.",
        ),
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 21,
        "carried": "yes",
        "taken": "with the check's words",
        "where": j(
            "The head (44 to 46). Counted: 13 marks stand in the text, and each is a point of 14.2; five",
            "points of 14.2 stand in passages without a mark (4.3, 5.1, 6.4, 7.1 with 7.2, 7.4), as the",
            "new words allow.",
        ),
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 22,
        "carried": "yes",
        "taken": "one wording with rulings-check 2, ending with this check's sentence",
        "where": "4.4 (721 to 724).",
        "what_is_missing": "",
    },
    {
        "check": "builder",
        "finding": 23,
        "carried": "yes",
        "taken": "with the check's words",
        "where": j(
            "The table of 5.1 (777). Held against contact_a.py, lines 58 to 64: the length is taken in x,",
            "y and depth; the middle lies within 1.5 mm in x and in y; a lumen ends at the deeper node",
            "plus its radius.",
        ),
        "what_is_missing": "",
    },
]
assert len(carried) == 30

# ---------------------------------------------------------------------------------------------
# the twelve rulings
# ---------------------------------------------------------------------------------------------
rulings = [
    {
        "ruling": "R22",
        "holds": True,
        "where": j(
            "The head (13 to 24), 0.1 (65), 0.4 (157 to 161 and rows 22 to 33, lines 197 to 208), 2.5",
            "(406), 9.1 (1349); the record final2/apply.json.",
        ),
        "what_is_wrong": j(
            "Nothing. Every finding is taken. The four pairs of findings that speak of one sentence have",
            "one wording each. Where words were fitted the record says so (" + str(fitted) + " of the 30 are",
            "'fitted'), and eight fits stand in 14.1 as readings. The sentences that became untrue are",
            "named (32 entries). One of them goes a little further than a finding asks: see",
            "changes_for_nothing.",
        ),
    },
    {
        "ruling": "R23",
        "holds": True,
        "where": j(
            "9.2 (1395 to 1398); section 13, point 14 (1930 to 1945) and 'After the step' (1968 to 1970);",
            "9.4 (1468 to 1474); 6.3 (946 to 947); the table of 2.3 (325); 9.1 (1364).",
        ),
        "what_is_wrong": j(
            "Nothing. The result does not say that nobody opened the sealed scores: it says what the",
            "digests and the lists of opened files show, and that it cannot say more. All five parts of",
            "the coordinator's part are said as the coordinator's, with 'No point of the gate hangs on any",
            "of this'. The time 12:07 UTC is quoted as the coordinator's. The text's own reading: the",
            "file kept/NO_LOOK_BEFORE_THE_PROTOCOL.md, written by train_step0.py before its first kept",
            "file, and in rehearsal runs A and C too (14.1, point 1).",
        ),
    },
    {
        "ruling": "R24",
        "holds": True,
        "where": j(
            "11.1, point 10 (1632 to 1640); 6.2 (899 to 908 and 919 to 923); 6.5 (1009 to 1010 and 1032",
            "to 1034); the role look (338); 2.4 (357 to 359); 10.1 (1498).",
        ),
        "what_is_wrong": j(
            "Nothing against the ruling. No place has a scorer write more into sealed/ than the list, and",
            "no place forms a move from the second scorer. I read the byte copy: handed two lumen marks",
            "and no tail label it gives 18 names, and they are the 18 of the list; its file also says",
            "where it took 'the scan could show' from and whether its masks agree, as the text now says;",
            "it prints nothing. Two unchanged sentences sit a little off the list: new findings 2 and 3.",
        ),
    },
    {
        "ruling": "R25",
        "holds": True,
        "where": j(
            "11.2 (1703 to 1716); 11.3 (1811 to 1818); 11.1, points 2, 11, 12 and 14 (1603 to 1607, 1643",
            "to 1655); 6.4 (997 to 999); 6.5 (1041 to 1045); 9.1 (1362, 1366); 9.2 (1380 to 1383); 10.4",
            "(1581 to 1582).",
        ),
        "what_is_wrong": j(
            "Nothing. I searched the whole text for 'twice', 'second call', 'both calls', 'two calls',",
            "'first call', 'third call', 'last call', 'once more' and 'again'. No place reads as if the",
            "gate were called twice. 'Before the second call of the gate' at the head of section 7 (1078)",
            "did not change and stays true: stops.json is step 7 of 11.3 and the second call is step 8.",
            "'The point is held twice' (1794) is said of point 14, at the second and at the third call.",
            "The text's own reading: the third call also holds point 10, which builder 4's words do not",
            "name (14.1, point 2).",
        ),
    },
    {
        "ruling": "R26",
        "holds": True,
        "where": j(
            "The head (35 to 39); 10.3 (1544 to 1547); 11.1 (1606 to 1607, 1661, 1697 to 1698); 11.2,",
            "points 5, 6, 10, 11 and 14 (1736 to 1740, 1753 to 1761, 1792 to 1793); the table of 2.3 (327);",
            "4.2 (627 to 630, 640 to 641); 9.1 (1352, 1369, 1370); 11.3, step 2.",
        ),
        "what_is_wrong": j(
            "Nothing. The two lines have builder 6's words. The word after a stop is fitted (14.1, point",
            "5): 'the plan ends' after a stop of 7.1 alone, and a third form, 'the step does not go on',",
            "after a stop of 7.4, because 7.4 says that none of its stops ends the plan. The gate's search",
            "of what was printed is made at point 11, for the rehearsal: see new finding 4.",
        ),
    },
    {
        "ruling": "R27",
        "holds": True,
        "where": "11.1, point 3 (1612 to 1617); the table of 2.3 (324); 14.1, point 8; the list in the record.",
        "what_is_wrong": j(
            "Nothing. The list stands in the record (61 files) and I held it against sections 2.2, 2.3",
            "and 2.5 and against the disk. 'Hold by digest' stands for 'name' (14.1, point 8). Every",
            "closed place that this reading was told of lies under one of the named paths.",
        ),
    },
    {
        "ruling": "R28",
        "holds": True,
        "where": j(
            "2.3 (331, 335 to 336, 343 to 346); 2.4 (356 to 363); 11.1 (1591 to 1595, 1656 to 1658); 14.2,",
            "point 2 (2038 to 2040); the table of 2.3 has 'the six roles' (324).",
        ),
        "what_is_wrong": j(
            "Nothing. No place still counts five roles. The text's own reading: beside LOG.md and opened/",
            "the runner reads the script whose SHA-256 it takes, which ruling 25 asks of it (14.1, point",
            "3).",
        ),
    },
    {
        "ruling": "R29",
        "holds": True,
        "where": "11.2, point 11 (1761 to 1765) and point 14 (1794 to 1796); row 29 of 0.4 (204).",
        "what_is_wrong": j(
            "Nothing. The text's own reading: 'that much' is the peak of rehearsal run A, and 'free' is",
            "the line MemAvailable of /proc/meminfo (14.1, point 4).",
        ),
    },
    {
        "ruling": "R30",
        "holds": True,
        "where": j(
            "6.5 and 8.2 (builder 1); 9.2 (builder 8); 6.2 (builder 9); 11.1 (builder 12); 7.4 (builder",
            "13); 9.1 (builder 14, rulings-check 4); 7.2 and 11.1 (builder 17); 6.3, 6.4, 10.3 (builder",
            "18); 5.2 (builder 19); 11.1, 2.3, 3.3 (builder 20); the head (builder 21); 5.1 (builder 23);",
            "4.4, section 1, 9.4 (rulings-check 2 with builder 22); 11.2 and 11.1 (rulings-check 3); 10.4,",
            "7.2, 7.1, 0.4 (rulings-check 7).",
        ),
        "what_is_wrong": j(
            "Nothing. Each small thing stands where its check puts it. Three of them lie in 7.1 and 7.2:",
            "see ruling 32.",
        ),
    },
    {
        "ruling": "R31",
        "holds": True,
        "where": "The fixed sentence of 5.2 (828 to 830); 3.3 (521 to 522); 14.2 (2032 to 2034).",
        "what_is_wrong": "Nothing.",
    },
    {
        "ruling": "R32",
        "holds": False,
        "where": "10.1 (1483 to 1510), 10.2 (1524 to 1527), 10.4 (1564 to 1585); the page for the owner.",
        "what_is_wrong": j(
            "Only its last clause, and only to the letter. Everything that the ruling orders is done: the",
            "hours and the disk are worked out again row by row, the page carries the new hours, and no",
            "rule, no number of a rule, no seed, no list of eyes and no threshold moved. But sections 7.1",
            "to 7.3 and 8 differ in five places, not in two. Two are the forms that the ruling names (X",
            "and Y in 7.2; the spread of m in 8.2). Three more are small things of rulings-check 7 that",
            "ruling 30 itself takes: 'brief' replaced in 7.1, where G and r come from in 7.1, the mark of",
            "omission in the quote of 7.2. In them no number, no rule and no fixed sentence moved (the",
            "numbers of 7.1 to 7.3 before and after are the same but for 5,382, 0.023 and 0.043, which",
            "builder 17 brings and 7.2 already had). Rulings 30 and 32 cannot both be kept to the letter",
            "in these three sentences; the text follows ruling 30, and the mender says so (question 2 of",
            "the record). The coordinator says which holds: new finding 1.",
        ),
    },
    {
        "ruling": "R33",
        "holds": True,
        "where": "Row 33 of the table of 0.4 (208); the row of 9.1 (1349).",
        "what_is_wrong": j(
            "Nothing. The ruling asks no sentence of the step. What this reading writes lies in",
            "final2_check_carried/ and falls under 'every other file of the step's folder that is older",
            "than text_of_step_0.sha256'.",
        ),
    },
]
assert len(rulings) == 12

# ---------------------------------------------------------------------------------------------
# changes that are for no finding and no ruling
# ---------------------------------------------------------------------------------------------
changes_for_nothing = [
    {
        "where": j(
            "6.5, lines 1059 to 1060 (named change 41, its last part), and 14.1, lines 1984 to 1989",
            "(named change 99, its first paragraph).",
        ),
        "what_changed": j(
            "The text had two readings of ruling 17 that waited for the coordinator: for which scores the",
            "spreads at the two ends are written (U and L in the row 'all'), and how the two spreads are",
            "formed. It marked them *(proposal)* in 6.5 and listed them in 14.1. Now the mark is gone",
            "('decided since: 14.1'), and 14.1 says that both 'are decided since and wait no longer: the",
            "coordinator confirmed them in writing (`COORDINATOR_ON_THE_APPLY_STAGE_1134.md`, point 1,",
            "which stands beside this text)'.",
        ),
        "what_it_is_for": j(
            "For the forms it follows builder 1 and ruling 30, which decide them. For the row 'all' it is",
            "for no finding and no ruling of 22 to 33: it rests on the coordinator's word of 11:34. That",
            "word does confirm the row and the forms in its point 1 (read). But it says of itself that it",
            "is no ruling that the text has to hold, and the text does not hold it by digest (its",
            "SHA-256 is " + WORD_OF_1134 + ").",
        ),
        "how_grave": j(
            "Small, and told: it is question 4 of the mender's record. No rule and no number hangs on it.",
            "A later change of that file would not be noticed, and nothing of the step reads it.",
        ),
        "ways_to_settle": [
            j(
                "Let it stand (my advice). The word is the coordinator's own, 9.1 lists the file, and the",
                "coordinator who fixes the text confirms the row 'all' once more by doing so.",
            ),
            {
                "or_keep_the_row_as_a_reading_of_the_text": [W4A, W4B],
                "note": j(
                    "Two named changes, applied after the 103. The mark of 6.5 then stands in a passage",
                    "that 14.1 names, as the head asks.",
                ),
            },
        ],
    }
]
nothing_else_changed = j(
    "No other changed line is for nothing. The 103 named changes give the new text to the byte, so",
    "no line changed outside them. I read every one against its finding or ruling. 64 are tagged",
    "finding, 10 ruling and 29 followed through. The followed-through changes are the places where",
    "a count or a list became untrue: three files of rulings and 33 rulings (the head, 0.1, 0.4,",
    "2.5, 9.1), six roles, three calls of the gate, the new files (9.1), what the copies may change",
    "(2.3), `scratch/` and `eyes.json` (3.3, 3.4), and what section 14 still lists.",
)

# ---------------------------------------------------------------------------------------------
# the numbers
# ---------------------------------------------------------------------------------------------
numbers = [
    {
        "what": "the difference",
        "found": j(
            "My own diff of final/text_of_step_0.md (SHA-256 " + SHA_OLD + ", as stated) against",
            "final2/text_of_step_0.md is final2/difference.txt line for line, but for its two head lines,",
            "which in mine carry the times of the files.",
            f"{went} lines of the old text changed or went; {came} lines are new or changed; 1,675 of",
            f"the 1,826 old lines are untouched; {hunks} hunks at three lines of context. The record",
            "counts the same.",
        ),
        "right": True,
    },
    {
        "what": "the named changes",
        "found": j(
            "Applied in their order to the old text, with the three values that the command of the mend",
            "read from the clock, the 103 named changes give the new text to the byte. changed_passages.md",
            "holds the old and the new words of each.",
        ),
        "right": bool(changes_give_the_text),
    },
    {
        "what": "every SHA-256 that the text states",
        "found": j(
            "33 different digests stand in the text, 36 times. 30 are of files, and each is that of its",
            "file: the draft, the mended text, the text that carried rulings 1 to 21, the three files of",
            "rulings (c690e073...423e, 611eaa8d...5bbb, dac09272...6fc2, each taken with sha256sum), the",
            "six files of 2.2, the nine of 2.3, the three fixed texts of 3D-1, the judged design, the page",
            "that went to the owner (its copy in memo/ has the same bytes), the two files of parameters of",
            "the grower, the register's search script and drawn_numbers.txt. The maker's digest is the",
            "SHA-256 of the two lines that 2.2 names, and da11a0ae...3a2c in 11.2 is its short form. The",
            "two digests over folders came out again by the command of 2.1: 52 files of the grower, 43",
            "files of the frozen instrument.",
        ),
        "right": True,
    },
    {
        "what": "the grower and the installation",
        "found": j(
            "Commit 8afc4d219422b5534d9229383d21939077735e21, tree 4c88768b...9623, committed",
            "2026-12-06T03:57:53+00:00 by its own record; git --no-optional-locks status --porcelain",
            "prints nothing; /opt/vev has version 0.1.dev26+g76810c3c6. All as 2.1 says. Nothing of the",
            "step stands in the step's folder.",
        ),
        "right": True,
    },
    {
        "what": "the hours of 10.1",
        "found": j(
            "The eleven rows add up to 3.34 to 4.73; the text says 3.3 to 4.7. The new row: 19 calls x 4",
            "scenes x 3.9 to 11.3 s = 296 to 859 s = 0.08 to 0.24 h. The last row is 0.05 to 0.15 where",
            "it was 0.05 to 0.13. Every other row is as it was; they gave 3.26 to 4.47.",
        ),
        "right": True,
    },
    {
        "what": "every place that states the head line of the hours",
        "found": j(
            "Three, and they agree: the row of the sum in 10.1 (1500), the sentence on what the owner is",
            "told (1510), and the page for the owner in the record. No place still has 4.5.",
        ),
        "right": True,
    },
    {
        "what": "the hours of 10.2",
        "found": j(
            "The two runs at the slow pace: 24,000 steps x 1.67 to 1.94 s = 11.13 to 12.93 h. The looks:",
            "0.45 to 0.61 h x 2.6 to 2.8 = 1.17 to 1.71 h. The scenes: 0.08 to 0.24 h x 2.6 to 2.8 = 0.21",
            "to 0.67 h. Rehearsal runs A and C: 500 steps, 0.20 to 0.22 h more. The whole step: 13.717 to",
            "17.346 h; the text says 13.7 to 17.3 and 'about 14 to 17'. No place still has 'about 13 to",
            "17'.",
        ),
        "right": True,
    },
    {
        "what": "the disk of 10.4",
        "found": j(
            "The seven rows add up to 383 to 483 MB; the text says 'about 380 to 480'. `scratch/`: 12 x 7.7",
            "to 9.0 = 92 to 108 MB, with one second growth 100 to 117 MB. At its fullest: 22 networks, the",
            "cache and the twelve are 440 to 529 MB, and with the small files 'about 450 to 550', below the",
            "bound of 600. The files written before the step: the folder holds",
            f"{folder_bytes / 1e6:.1f} MB as this file is written, counted without the folder of the",
            "other reader of ruling 33; the text says 'about 2 to 3 MB'. Free disk: the record of the",
            "mend has 11.88 GB for the",
            f"11.9 of the text; this command reads {free_gb:.1f} GB by the same call.",
        ),
        "right": True,
    },
    {
        "what": "the counts",
        "found": j(
            "Calls of the gate: three, wherever they stand (rows 25 and 29 of 0.4, 9.1, 9.2, 10.1, 11.1,",
            "11.2, 11.3, 14.1). Roles: six in the table of 2.3 and in its row of places.py; 14.2 has 'the",
            "sixth role' and 'the five other roles'. Scripts: the text states no count; the two new",
            "names, second_step0.py and run_torch_tests_step0.py, each stand in 2.4 and in 11.1. Looks:",
            "17 sets of weights are scored (16 looks of the long run, of which the sixteenth is its end,",
            "and the end of the short run), and 2 in the rehearsal: 19 calls of second_step0.py, in",
            "10.1 and in 11.1, point 10. Trainings: two runs and three runs of the rehearsal, wherever",
            "they stand. Rulings: 15 + 6 + 12 = 33 in three files. Findings: 7 + 23 = 30. Files of 3D-1",
            "that stay open to read: 61, of which 43 are the instrument's.",
        ),
        "right": True,
    },
    {
        "what": "X and Y of 7.2",
        "found": j(
            "0.018 x sqrt(8,900 / 5,382) = 0.0231 and 0.028 x sqrt(12,823 / 5,382) = 0.0432: the text and",
            "its test say 0.023 and 0.043. They are the two outer numbers that 7.2 already had for 5,382.",
        ),
        "right": True,
    },
    {
        "what": "the seeds against the register",
        "found": j(
            "No line of 3.1 or 3.2 changed. The 22 eyes, the eight numbers that are set aside and the 124",
            "seeds of scans stand in a run of no entry of register.json (186 entries; one entry of single",
            "seeds spans them between its smallest and its largest and does not hold them). None lies in",
            "444001 to 444999 or in 44400100 to 44499999, and none is 385035 or 385090. 90 and 91 stand",
            "in no entry of the kind training; as small numbers they lie inside runs of eyes and of",
            "scans, as before this mend. The text names the closed thousand only by its two ends, as",
            "closed. The entries for the register in the record are those of the earlier record but for",
            "the digest of the text.",
        ),
        "right": True,
    },
    {
        "what": "the page for the owner",
        "found": j(
            "250 words. Its numbers are the text's: 22 eyes; six eyes counted twice more; 8,000 and",
            "16,000 steps; 3.3 to 4.7 machine hours; about 14 to 17 hours without priority; about 0.05;",
            "0.03; half a day of building. Against the page of the earlier record it differs in five",
            "places: 4.7 for 4.5, 14 for 13, four words fewer in two sentences, and five new words on the",
            "seal ('by rule, not by lock,'). Ruling 32 asks for the hours only; the five words are the",
            "mender's and are told (question 7 of the record). They agree with section 13, point 14.",
        ),
        "right": True,
    },
]

# ---------------------------------------------------------------------------------------------
# new findings: words, each with a named change
# ---------------------------------------------------------------------------------------------
new_findings = [
    {
        "number": 1,
        "sentence": j(
            "Ruling 32: 'nothing in sections 7.1 to 7.3 and 8 but the forms that R30 names (the root of",
            "the quotient in 7.2; the form of the spread with which 8.2 gives m)'. Ruling 30: 'the four",
            "small things of rulings-check 7 (...; the quote with its mark of omission; where G and r of",
            "the scan come from; \"brief\" replaced as proposed)'.",
        ),
        "where": "7.1, lines 1131 to 1134 (named change 42); 7.2, line 1175 (named change 43).",
        "what_is_wrong": j(
            "The two rulings pull apart in three sentences. Three of the four small things of",
            "rulings-check 7 lie in 7.1 and 7.2, and ruling 32 lets these sections differ in two forms",
            "only. The text follows ruling 30. No number, no rule and no fixed sentence of sections 7 and",
            "8 moved by it: two of the three make a quote and a source true, and the third takes a word",
            "of how work is handed out away.",
        ),
        "how_grave": "Words, between two rulings of the coordinator. The mender did as ruling 30 says.",
        "words_to_put_instead": {
            "my_advice": j(
                "Change nothing in the text. Say in the note that settles the words that ruling 30 holds",
                "for these three sentences.",
            ),
            "to_keep_ruling_32_to_its_letter": {
                "how": j(
                    "Take the named changes 42 (closed-to-whoever-and-where-g-and-r-come-from) and 43",
                    "(quote-with-its-mark-of-omission) out of final2/changes_3_sections_7_to_10.txt, or",
                    "add the two changes below after the 103. Either way the old words come back to the",
                    "byte. 'Brief' then stands in 7.1 again and no longer in row 21 of 0.4, the quote",
                    "loses its mark of omission, and G and r are again laid to the package note, which",
                    "does not hold them. I do not advise it.",
                ),
                "the_two_changes": [BACK_42, BACK_43],
            },
        },
    },
    {
        "number": 2,
        "sentence": "6.2: 'Of what a scorer gives, only the names of point 3 are written, and they are written into `sealed/`.'",
        "where": "Line 896, four lines above the list that ruling 24 takes from builder 2 (903 to 906).",
        "what_is_wrong": j(
            "The sentence did not change, and it now says less than the list below it. Point 3 names L",
            "and U in three rows with their recalls, U in three bands and the score without a threshold.",
            "The list also has the counts of the three bands (`.positives`), in which the two scorers",
            "must agree (6.2, Twice). The table of 2.3 and the test of 11.1 say 'the names of 6.2',",
            "which can be read as either.",
        ),
        "how_grave": j(
            "Small. A builder who follows the list builds the right thing; to the letter two sentences",
            "of 6.2 name two sets.",
        ),
        "words_to_put_instead": W1,
    },
    {
        "number": 3,
        "sentence": j(
            "6.5: '... for every volume and as means, at every look and at both ends, from both scorers,",
            "but for the score without a threshold, which the first scorer alone has (6.2).'",
        ),
        "where": "Lines 1009 to 1010.",
        "what_is_wrong": j(
            "The byte copy of the second scorer writes the scores of every volume and no mean (its main,",
            "lines 436 to 471, read), and second_step0.py as 11.1, point 10, words it adds none. So",
            "'as means ... from both scorers' cannot be done to the letter, and a builder has to guess",
            "whether second_step0.py is to form means. Nothing needs them: the moves, the spreads and m",
            "are formed from the first scorer, and the two scorers are held against each other volume by",
            "volume. Builder 2's clause mended this sentence for the score without a threshold; the",
            "means were not followed through.",
        ),
        "how_grave": "Small. A builder has to guess; no number that leaves the step hangs on it.",
        "words_to_put_instead": W2,
    },
    {
        "number": 4,
        "sentence": j(
            "11.2, point 11: 'no score was printed: the gate searches what the looks, both scorers",
            "included, and the program of the moves printed (`opened/<name>.out`) for the names of the",
            "scores'. 11.1, point 2: 'it writes what every process prints into `opened/<name>.out`'.",
        ),
        "where": "11.2, point 11 (1758 to 1761) against 11.1, point 14 (1653 to 1655) and 11.2 (1712 to 1716).",
        "what_is_wrong": j(
            "This is in neither list and in no ruling, and the text does what rulings 25 and 26 say. The",
            "mender left it and asks (question 5 of the record). By builder 6 (3) what a process prints",
            "is now kept in a file outside sealed/. The gate searches that output for the rehearsal. For",
            "the 17 looks and ends of the two runs, their 17 calls of the second scorer and the last run",
            "of the program of the moves nothing searches it: result_step0.py holds points 10 and 12",
            "again, and the search is part of point 11. If a look printed a score by a fault, a level",
            "would stand in a file outside sealed/ and nobody would be told. The code is the code of",
            "the rehearsal and the tests hold what it may write, so this is unlikely.",
        ),
        "how_grave": j(
            "Small, and more a yes or a no of the coordinator than a word. With a no, the text stays as",
            "it is. With a yes, three named changes give result_step0.py the search; it costs seconds.",
        ),
        "words_to_put_instead": {"if_yes": [W3A, W3B, W3C]},
    },
]

# ---------------------------------------------------------------------------------------------
# the eight readings of 14.1, and the rules that no mend may move
# ---------------------------------------------------------------------------------------------
readings_of_14_1 = [
    "1. The mark with the kept weights: the file name, who writes it and when are the text's; that rehearsal runs A and C write it too goes beyond ruling 23, which speaks of the two runs. Harmless: the option does not differ between the runs.",
    "2. The third call also holds point 10: one point more than builder 4's words, which ruling 25 takes. It adds a check and takes none away.",
    "3. The runner reads the script whose SHA-256 it takes: rulings 25 and 28 cannot both be kept without it.",
    "4. 'That much' memory is the peak of rehearsal run A, and 'free' is the line MemAvailable: the ruling leaves both open.",
    "5. After a stop of 7.4 the word is 'the step goes on: <how>' or 'the step does not go on', and the result says 'none yet' where no word is given: builder 6's words offered 'the plan ends' after 7.4 too, which 7.4 and the head of the text rule out.",
    "6. A name of a score may also stand where the program of the moves names what differs between the two scorers: without it builder 12's 'only' would be against 6.2, which did not change. The gate also reads what the calls of the second scorer printed.",
    "7. Every role may read eyes.json, and the role look names looks.json: the first lets a training read a file that also has entries of threshold and development eyes; they hold counts, digests and seconds, no volume and no score.",
    "8. 'Hold by digest' for 'name': held with the list of 61 files.",
]
rules = [
    {"rule": "only arm R; two runs of 8,000 and 16,000 steps with seed 90; three rehearsals of 200 steps with seed 91", "moved": False, "note": "3.2, 6.1 and the table of 6.4 keep their numbers. The changed lines of 6.3 and 6.4 say how a kept file is written, when run C is killed, in which lines two logs are compared and that a mark is written. The row of train.py in 2.3 still forbids every change of seeds, windows, losses, optimiser, schedule and batch."},
    {"rule": "no rule without learning is scored on an eye of the package", "moved": False, "note": "9.4 now names 'the seven rules of 3D-1', the words of rule 2 itself, and says of C4 what 4.4 keeps. Nothing is kept or dropped that was not kept or dropped before."},
    {"rule": "no second arm is trained", "moved": False, "note": "No changed line speaks of another arm."},
    {"rule": "nothing printed or written is a difference between two arms or between an arm and a rule", "moved": False, "note": "The new files hold digests, losses of the training side, lists of processes, flags, a reading and printed output. No added sentence tells a difference of 3D-1 either."},
    {"rule": "no level of R's U or L on a development eye stands outside the sealed folder; spreads at the two ends are shown", "moved": False, "note": "The second scorer's file lies in sealed/. Outside it the mend adds the three ties, the forms of the spreads in words, started.json, READING.md, the peak memory and what processes printed. The last is new finding 4."},
    {"rule": "no test eye; no seed of 444001 to 444999", "moved": False, "note": "The new test names a file by `<n>`. The text holds no number of the thousand but its two ends."},
    {"rule": "eyes from commit 8afc4d2, 3 mm at the fovea; the unchanged maker of 3D-1 on its frozen instrument; the scratch truth; angiovue_3mm under its notice", "moved": False, "note": "Sections 2.1, 2.2 and 3.3 keep every digest, and each is that of its file. The scenes of the second scorer are built on the frozen instrument with the same preset (the byte copy, lines 331 to 366, read)."},
    {"rule": "the seeds as the text lists them", "moved": False, "note": "No line of 3.1 and 3.2 changed. The fourth list of places_step0.py holds the eight numbers that 3.2 sets aside."},
    {"rule": "the default lines are quoted and nothing is read against them", "moved": False, "note": "Rule 6 and 9.3 did not change. X and Y are still set beside no line."},
    {"rule": "nothing under three_d/exp1 is changed", "moved": False, "note": "Made firmer: a test, and the closed places by path."},
    {"rule": "every time in a file comes from the clock", "moved": False, "note": "The fixed words of the coordinator's lines and words carry '<time>' and are 'written by a command that reads the clock'. The mark carries the time. The two times of the text itself were read by the command that wrote it (filled_in.json). 12:07 UTC in section 13 is quoted as the coordinator's, as the two times of ruling 18 are."},
    {"rule": "no sentence says how the work was organised", "moved": False, "note": "'Brief' is gone. The new sentences of the head, of 0.4 and of 9.1 speak of 'two checks of the text' and of their findings, as the old head spoke of two readings of the draft. 'The script of the private notes archive' is ruling 23's own."},
]

not_checked = [
    "I did not read the changed passages as a builder would: whether each can be done to the letter is the other reader's question. Three things that I passed on the way and did not follow: whether the guard lets the gate read /proc/meminfo; whether the record of a look holds a peak memory; whether 'the networks' of the role make cover `scratch/`.",
    "The numbers of the text that no finding touched: I took the rows of 10.1 and 10.4 as they stand and added them up; I did not work the old rows out again from their sources.",
    "Whether a call of the second scorer with --cells takes the seconds of a first scan of a field, and how much memory a training holds: nobody has measured either, and I ran nothing.",
    "G 26.7 um and r 0.79 of field 2001, scan 0: I drew no number of a scan. I checked only that the package note does not hold them.",
    "The free disk at 12:52:14 UTC: I cannot read the past. The record's 11.88 GB fits what the same call reads now.",
    "The scripts of final2 (apply.py, hold.py, make_record.py) line by line. I made their results again by my own commands: the text from the named changes, the difference, every digest.",
    "The Python that holds PyTorch and every other closed place: not opened, not listed, not searched.",
    "final2_check_builder: not opened. A du and an ls of the step's folder counted its size and one entry and showed no name of a file in it.",
    "The earlier rulings 1 to 21 against the text: the earlier check did that, and no line that carries them changed but those named above.",
]

what_i_read_and_ran = [
    "Read whole: the third rulings; the first and second rulings and the coordinator's word of 11:34; the seven findings of final_check_rulings/check.json and the 23 of final_check_builder/check.json; final2/difference.txt (1,043 lines); the new text (2,057 lines); final2/apply.json.",
    "Read in parts, none of them closed: of 3D-1 harness/scores_second.py (head, score, shown_by_the_cells, main), harness/scores.py (names), harness/evaluate.py (one line), harness/places.py (free_gb and the closed places); package/contact_a.py (lines 50 to 100); the judged design (one line); the package note (a search for three numbers); the register (its entries and free ranges); final2/changes.json, changed_passages.md, filled_in.json and the head of apply.py.",
    "Ran, all read only or inside final2_check_carried: diff; sha256sum and hashlib on the 31 files; the digest command of 2.1 in the grower's source and in the frozen instrument's; git --no-optional-locks rev-parse, status and log in the grower; a look-up of the version in /opt/vev; grep on the two texts; ps, nproc, free; du and shutil.disk_usage; arithmetic; a script that applies the 103 named changes to the old text; and this script.",
    "Not done: nothing of the step was built; no eye was grown; no number of a scan was drawn; no volume was made; nothing was trained or scored. No file outside final2_check_carried was written or changed. The tool that writes files refused no file name; this file is written by a script so that its time comes from the clock.",
]

check = {
    "written_utc": written_utc,
    "question": "Is every finding carried as ruled, and did nothing else change?",
    "text": str(NEW),
    "sha256_of_the_text_i_read": sha_new,
    "sha256_of_the_text_that_the_two_checks_read": SHA_OLD,
    "verdict": "words to settle: the coordinator can settle them",
    "verdict_in_words": j(
        "Every one of the thirty findings is carried, in every place that it touches; one (builder 2)",
        "leaves a clause of an unchanged sentence beside it that says less than its list. Eleven of the",
        "twelve rulings hold as written. Ruling 32 holds in everything that it orders and in every",
        "number; its last clause is not met to the letter, because ruling 30 itself sends three small",
        "changes of words into 7.1 and 7.2. Nothing else changed: the 103 named changes give the new",
        "text to the byte, and each is for a finding, for a ruling or for a sentence that a finding made",
        "untrue, but for one tidying in 6.5 and 14.1 that rests on the coordinator's word of 11:34.",
        "Every digest in the text is that of its file. The hours, the disk and the counts add up. No",
        "seed, no rule and no number of a rule moved. What is left is words and choices that are the",
        "coordinator's: the clash of rulings 30 and 32 in three sentences; the eight readings of 14.1,",
        "which stand until the coordinator changes them; the two readings of ruling 17 that the text",
        "now calls decided; and the small changes of words that the new findings name. If all of it",
        "stands as it is, the text can be fixed with the digest above. If one word changes, apply.py",
        "reads the clock again and the text gets another time and another digest.",
    ),
    "the_difference": {
        "lines_of_the_old_text_that_changed_or_went": went,
        "lines_that_are_new_or_changed": came,
        "hunks_with_three_lines_of_context": hunks,
        "my_diff_is_final2_difference_txt_but_for_its_two_head_lines": bool(same_difference),
        "the_103_named_changes_give_the_new_text_to_the_byte": bool(changes_give_the_text),
    },
    "findings_carried": carried,
    "rulings": rulings,
    "changes_for_nothing": changes_for_nothing,
    "nothing_else_changed": nothing_else_changed,
    "sections_7_1_to_7_3_and_8": j(
        "Compared word by word. They differ in five places. Two are the forms that ruling 32 names: X",
        "and Y in 7.2 (1204 to 1205) and the form of the spread in 8.2 (1309 to 1310). Three are small",
        "things of rulings-check 7 that ruling 30 takes: 7.1 (1131 to 1132, 1132 to 1134) and 7.2",
        "(1175). 7.3 and 8.1 and 8.3 did not change at all. No number left these sections; 5,382, 0.023",
        "and 0.043 came into 7.2 with builder 17. 7.4 has one line more (builder 13).",
    ),
    "the_rules_that_no_mend_may_move": rules,
    "the_eight_readings_of_14_1": {
        "what_they_are": j(
            "Places where the text fitted the words of a check or filled room that a ruling left. The",
            "text says of each that it stands until the coordinator changes it before the text is fixed.",
            "The record puts them to the coordinator (question 1). None moves a rule or a number.",
        ),
        "one_by_one": readings_of_14_1,
    },
    "numbers": numbers,
    "new_findings": new_findings,
    "how_a_word_is_changed": j(
        "As the record of the mend says: add a named change to a file changes_*.txt of final2 (its old",
        "words must stand once in the text when it is applied), then run apply.py, hold.py and",
        "make_record.py. Every old text given above stands exactly once in the text as it is; this",
        "command checked that. A line break in the given words is a line break of the text.",
    ),
    "not_checked": not_checked,
    "what_i_read_and_ran": what_i_read_and_ran,
}

out = HERE / "check.json"
out.write_text(json.dumps(check, indent=1, ensure_ascii=False) + "\n")
back = json.loads(out.read_text())
assert len(back["findings_carried"]) == 30 and len(back["rulings"]) == 12
print(written_utc, out, len(out.read_bytes()), "bytes")
print("carried:", {k: sum(1 for f in carried if f["carried"] == k) for k in ("yes", "in part", "no")})
print("rulings that hold:", sum(1 for r in rulings if r["holds"]), "of", len(rulings))
print("free GB now: %.2f; folder MB now: %.2f" % (free_gb, folder_bytes / 1e6))
