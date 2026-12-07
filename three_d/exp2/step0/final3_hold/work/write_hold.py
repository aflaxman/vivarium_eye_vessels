"""Write ``../hold.json``: what was held of the text of step 0 after the fourth rulings.

The words of the record are typed here. What can be read from the files is read here, by the
command that writes the record: the two digests of the text, the counts of the difference,
the size of the step's folder, the free disk and the time. It reads the two texts, the
difference that was made beside it, the changes of the sixth file through ``apply.py``, the
record ``settled.json`` and the two readings. It writes ``hold.json`` and nothing else.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

HOLD = Path(__file__).resolve().parents[1]
STEP = HOLD.parent
FINAL2 = STEP / "final2"
KEPT = FINAL2 / "as_the_two_readers_read_it"
BEFORE = KEPT / "text_of_step_0.md"
NOW = FINAL2 / "text_of_step_0.md"
SHA_BEFORE = "f8149eca02701dcbaafec2dc03563894efdc62fe1984e68a094d38f5ac5b3316"
SHA_REPORTED = "5a4bd586fff6e082875c4d90e0065b0816b0b54933dc8876f6952a30c7c47742"


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BRACKET = "the bracket that names the ruling is added: "

FINDINGS = [
    ("carried", 1, "yes", "as ruling 35 decides",
     "No word of the text. 7.1, 7.2 and 14.1 are line for line those of the text before; the mark of "
     "omission (line 1192), where G and r come from (lines 1150 to 1151) and 'whoever writes or reads' "
     "(lines 1148 to 1149) stand as ruling 30 had them. Row 35 of 0.4 (line 218) says that ruling 30 "
     "holds there.", []),
    ("carried", 2, "yes", "word for word",
     "6.2, line 912.", ["114 names-listed-below"]),
    ("carried", 3, "yes", "as ruling 34 joins: the words of second builder 17 carry it; its own words "
     "('but for the means and the score without a threshold') do not stand, as ruled",
     "6.5, Sealed, lines 1026 to 1027.", ["116 sealed-means-from-the-first-scorer"]),
    ("carried", 4, "yes", "as ruling 34 joins: its first and its third change word for word, the first with "
     "'(rulings 25 and 34; 11.2)' for '(ruling 25; 11.2)'; in the place of its second change the words of "
     "second builder 8",
     "11.1, point 14, lines 1700 to 1702; 11.2, second paragraph, lines 1767 to 1770; the list of 9.2, "
     "lines 1410 to 1411. Followed through in 11.3, step 12, lines 1883 to 1884. As joined, 11.1 and 9.2 say "
     "that the search is in what every process after the third call printed, and 11.2 names the looks, both "
     "scorers and the program of the moves: the first holds the second, and neither says 'only'.",
     ["137 build-the-result-searches-what-was-printed", "141 gate-the-search-once-more",
      "123 result-searched-what-was-printed", "147 order-the-result-searches"]),
    ("second builder", 1, "yes", BRACKET + "'(ruling 36)' after 'counts as held'",
     "11.2, first paragraph, lines 1756 to 1758.", ["139 gate-a-point-that-a-word-let-pass"]),
    ("second builder", 2, "yes", BRACKET + "'(ruling 36)' after 'into its record'",
     "7.4, the paragraph after its list, lines 1266 to 1273. Followed through: the table of 2.3, the row "
     "of places.py (line 337), and the row of LOG.md in 9.1 (line 1398).",
     ["117 how-a-stop-is-written-and-passed", "109 table-places-the-line-of-a-stop",
      "122 log-the-lines-of-the-stops"]),
    ("second builder", 3, "yes", BRACKET + "'(7.1, 7.4; ruling 36)' for '(7.1, 7.4)'",
     "2.3, below the table of the roles, lines 357 to 359.", ["111 roles-every-role-reads-the-log"]),
    ("second builder", 4, "yes", BRACKET + "'(ruling 36)' after 'with its time'",
     "11.1, point 8, lines 1667 to 1669.", ["133 build-the-stops-read-the-word"]),
    ("second builder", 5, "yes", BRACKET + "'(ruling 36)' after 'the looks of the two runs'",
     "11.1, point 11, lines 1686 to 1690.", ["134 build-the-moves-after-a-word-and-twice"]),
    ("second builder", 6, "yes", BRACKET + "'(rulings 30 and 36)' for '(ruling 30)'",
     "9.2, the paragraph on a stop of 7.4, lines 1431 to 1435.", ["124 result-tells-every-stop-of-7-4"]),
    ("second builder", 7, "yes", "fitted in its place, as ruling 34 allows and the record says: its two new "
     "sentences stand word for word as a paragraph of their own below the first paragraph of 11.2, not "
     "after its first sentence; '(ruling 37)' is added at their end",
     "11.2, lines 1761 to 1764; the first sentence 'The gate is called three times (ruling 25).' stands "
     "as it was (line 1750). Followed through: the row of the gate in 9.1 (line 1390).",
     ["140 gate-a-call-that-does-not-hold", "121 gate-file-every-making"]),
    ("second builder", 8, "yes", BRACKET + "'(ruling 34)' after 'is a stop of 7.4'; one wording with carried 4",
     "11.2, second paragraph, lines 1767 to 1770.", ["141 gate-the-search-once-more"]),
    ("second builder", 9, "yes", "word for word",
     "11.1, point 14, lines 1697 to 1698.", ["136 build-the-result-reads-the-originals"]),
    ("second builder", 10, "yes", "word for word",
     "11.2, point 9, lines 1807 to 1808.", ["142 gate-point-9-what-the-tests-printed"]),
    ("second builder", 11, "yes", BRACKET + "'(ruling 37)' after 'but for the seconds'",
     "11.2, point 11, lines 1814 to 1816.", ["143 gate-point-11-kept-weights-and-logs"]),
    ("second builder", 12, "yes", BRACKET + "'(ruling 37)' after 'the files that Python opened'",
     "11.1, first paragraph, lines 1624 to 1626.", ["129 build-every-record-holds-the-peak-memory"]),
    ("second builder", 13, "yes", BRACKET + "'(ruling 37)' after 'which has no guard either'",
     "11.1, point 12, lines 1691 to 1695. Followed through in the three sentences that said whom the "
     "runner starts: 11.1, first paragraph (lines 1627 to 1628) and point 2 (lines 1631 to 1632), and the "
     "last paragraph of 2.3 (lines 366 to 367).",
     ["135 build-start-run-and-the-watcher", "130 build-who-else-has-no-guard",
      "131 build-the-runner-does-not-start-start-run", "112 runner-sets-for-what-it-starts"]),
    ("second builder", 14, "yes", BRACKET + "'(ruling 37)' after 'with the reason'",
     "8.2, last paragraph, lines 1353 to 1356. The three fixed sentences of the table of 8.2 (lines 1331 "
     "to 1333) are as they were.", ["118 not-read-where-no-move-was-formed"]),
    ("second builder", 15, "yes", BRACKET + "': ruling 37' inside its own bracket, after 'stop nothing'",
     "11.2, point 12, What a hit means, lines 1843 to 1845. Followed through: the planted command line of "
     "the test in 11.1, point 15 (line 1734).",
     ["145 gate-point-12-a-command-line-of-the-step", "138 tests-a-command-line-of-the-step"]),
    ("second builder", 16, "yes", BRACKET + "'(4.3; ruling 37)' for '(4.3)'",
     "11.1, point 6, lines 1662 to 1665.", ["132 build-the-drawn-numbers-of-a-replacing-eye"]),
    ("second builder", 17, "yes", "word for word; its words carry carried 3 as well (ruling 34)",
     "6.5, Sealed, lines 1026 to 1027.", ["116 sealed-means-from-the-first-scorer"]),
    ("second builder", 18, "yes", BRACKET + "'(ruling 37)' after 'is made again first'",
     "6.2, after Twice, lines 952 to 954.", ["115 a-cut-call-that-had-removed-marks"]),
    ("second builder", 19, "yes", BRACKET + "'(ruling 37)' after 'than 10.4 counts'",
     "11.3, step 10, lines 1878 to 1880.", ["146 order-look-by-look"]),
    ("second builder", 20, "yes", BRACKET + "'(ruling 37)' after 'refuses while less is free'",
     "11.2, point 11, lines 1825 to 1827.", ["144 gate-point-11-memory-before-the-long-run"]),
    ("second builder", 21, "yes", BRACKET + "'(ruling 37)' after 'by no line of its own'",
     "10.1, below the table, lines 1532 to 1535. No number of the row of the scenes moved.",
     ["126 hours-what-the-seconds-of-a-scene-hold"]),
    ("second builder", 22, "yes", "word for word",
     "9.4, first point, line 1472.", ["125 never-written-of-c4-the-bounds"]),
    ("second builder", 23, "yes", BRACKET + "'(ruling 37)' after 'for every row'",
     "Section 13, point 14, lines 2001 to 2004.", ["148 moves-bound-a-level-from-both-sides"]),
    ("second builder", 24, "yes", BRACKET + "'(ruling 37)' after the closing quote of 'of the coordinator'",
     "The head, An addendum, lines 44 to 46.", ["105 head-word-of-the-owner"]),
    ("second builder", 25, "yes", "word for word",
     "2.3, the roles of the step, the row make, line 349.", ["110 roles-make-reads-scratch"]),
    ("second builder", 26, "yes", BRACKET + "'(ruling 37)' after the form of the time",
     "10.3, second point, lines 1577 to 1580.", ["127 form-of-the-time-of-a-line"]),
]

RULINGS = [
    ("R34", True,
     "Nothing in what the ruling orders. All thirty findings are taken; the two pairs are joined as it says "
     "(6.5 has the words of second builder 17; the search after the third call has the three changes of "
     "carried 4 with the words of second builder 8 in 11.2); carried 2 stands as worded; the one fitting "
     "(second builder 7) and the eight sentences that a finding made untrue or left short, which were "
     "followed through, are said in final2/settled.json. "
     "The fourth file of rulings is held by its digest at the head and in 2.5. One clause of the row that "
     "carries this ruling in 0.4 is not exact: see sentences_left_untrue."),
    ("R35", True,
     "Nothing. No word of 7.1, 7.2 or 14.1 changed, and 6.5 still says 'decided since: 14.1'. Row 35 of 0.4 "
     "says that ruling 30 holds for the three sentences and that this ruling confirms the two readings of "
     "ruling 17. The text holds the file of the ruling by its digest."),
    ("R36", True,
     "Nothing. All six places have the reader's words: 11.2 (a point counts as held), 7.4 (the fixed line, the "
     "one function, which stops a word answers, how a script or a call goes on), 2.3 (every role may read "
     "LOG.md), 11.1, points 8 and 11 (the two scripts are run again), 9.2 (the result tells every stop that "
     "stands in LOG.md). The last sentence of the ruling stands in row 36 of 0.4; the head already says that "
     "a word changes no seed, no asked scan, no bound and no sentence of sections 7 and 8, and 7.4 that none "
     "is mended in silence."),
    ("R37", True,
     "Nothing. Second builder 9 to 16 and 18 to 26 stand each where its reader puts it, with its words; "
     "second builder 7 has its words as a paragraph of its own in 11.2, fitted as ruling 34 allows. 8.2 has "
     "one case more of 'not read' and its three fixed sentences are as they were."),
    ("R38", True,
     "Nothing. No row of 10.1 or of 10.4 moved and no line of 10.2; the head line of the hours is as it was "
     "(3.3 to 4.7; about 14 to 17 without priority). One sentence below the table of 10.4 moved: the files "
     "written before the step add about 4 MB, for 'about 2 to 3'. This holding is the one that the ruling "
     "asks for."),
]

PROPOSED_OLD = "the fourth file of rulings is named at the head of this text and in 0.1, 0.4, 2.5 and 9.1;"
PROPOSED_NEW = (
    "the fourth file of rulings is named at the head of this text and in 0.1, 2.5 and 9.1, and counted in 0.4;"
)


def main() -> int:
    before, now = BEFORE.read_text(), NOW.read_text()
    sha_before, sha_now = sha256_of(BEFORE), sha256_of(NOW)
    if sha_before != SHA_BEFORE:
        raise SystemExit("The kept text is not the text before.")
    if sha_now != SHA_REPORTED:
        raise SystemExit("The text now is not the text that was held.")
    apply = load(FINAL2 / "apply.py", "apply_of_final2")
    new = apply.changes_of(FINAL2 / "changes_6_the_two_readers.txt")
    lines_of = json.loads((HOLD / "work" / "lines_of_the_changes.json").read_text())
    difference = (HOLD / "difference_mine.txt").read_text().split("\n")
    theirs = (FINAL2 / "difference_settled.txt").read_text().split("\n")
    went = [line for line in difference[2:] if line.startswith("-")]
    came = [line for line in difference[2:] if line.startswith("+")]
    hunks = sum(1 for line in difference if line.startswith("@@"))
    if difference[2:] != theirs[2:]:
        raise SystemExit("The two differences are not the same.")
    if now.count(PROPOSED_OLD) != 1:
        raise SystemExit("The old words of the one change do not stand once.")
    labels_used = {name.split(" ", 1)[1] for entry in FINDINGS for name in entry[5]}
    of_a_finding = {c["label"] for c in new if c["kind"] == "finding"}
    if not of_a_finding <= labels_used:
        raise SystemExit(f"A change of a finding stands under no finding: {of_a_finding - labels_used}")
    for entry in FINDINGS:
        for name in entry[5]:
            number, label = name.split(" ", 1)
            if lines_of[label][0] != int(number):
                raise SystemExit(f"{name}: not its number.")

    settled = json.loads((FINAL2 / "settled.json").read_text())
    page = settled["page_for_the_owner"]
    folder_kb = int(subprocess.run(["du", "-sk", str(STEP)], capture_output=True, text=True, check=True).stdout.split()[0])
    free = shutil.disk_usage(STEP).free / 1e9
    clock = time.gmtime()

    by_change = []
    how_held = {
        "finding": "for a finding",
        "ruling": "for ruling 38",
    }
    short_not_untrue = {"gate-file-every-making", "log-the-lines-of-the-stops", "order-the-result-searches"}
    fourth_file = {
        "head-fourth-rulings", "places-the-fourth-rulings", "rulings-how-many-now", "rulings-table-34-to-38",
        "texts-fourth-rulings", "files-the-fourth-file-of-rulings", "files-four-files-of-rulings",
    }
    for change in new:
        number, first, last = lines_of[change["label"]]
        if change["label"] in fourth_file:
            held = "for the fourth file of rulings: the text holds it as it holds the three before it"
        elif change["label"] in short_not_untrue:
            held = "for a sentence that a finding left short of what its words say elsewhere; not untrue before, whole now"
        elif change["kind"] == "followed through":
            held = "for a sentence that a finding made untrue"
        else:
            held = how_held[change["kind"]]
        by_change.append(
            {
                "number": number,
                "change": change["label"],
                "kind": change["kind"],
                "for": change["for"],
                "place": change["place"],
                "lines_of_the_text_now": [first, last],
                "held_as": held,
            }
        )

    record = {
        "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", clock),
        "sha256_of_the_text_before": sha_before,
        "sha256_of_the_text_now": sha_now,
        "verdict": "fix it after the changes I list",
        "verdict_in_words": (
            "What was ruled was done, and nothing else was changed. All thirty findings have their named "
            "changes, rulings 34 to 38 hold, every digest that the text names is that of its file, and no "
            "rule, seed, list of eyes, threshold, bound or fixed sentence moved. I list one change: a clause "
            "of row 34 in the table of 0.4 says that the fourth file of rulings is named in 0.4, and it is "
            "not. It is a pointer; no rule, number or digest hangs on it and nothing is built from it. With "
            "that clause changed, or with the coordinator's word that it stands, the text can be fixed. "
            "No change is for nothing, and I found no sentence of before that a change made untrue and "
            "left as it was."
        ),
        "the_text_before": str(BEFORE),
        "the_text_now": str(NOW),
        "the_digests": {
            "the_text_before": sha_before + " (as stated)",
            "the_text_now": sha_now + " (as the settling reports)",
            "made_again": "final2/apply.py --again: 'made again: the same bytes', " + sha_now
            + ". It wrote nothing.",
            "held_against_the_files": (
                "final2/hold.py ran to its end: 34 digests stand in the text (38 places; the four files of "
                "rulings stand twice each), and each is the digest of its file; the grower stands at its "
                "commit and its tree, clean, with 52 files of source and no compiled file; the frozen "
                "instrument has 43 files; /opt/vev holds version 0.1.dev26+g76810c3c6, which the text names; "
                "nothing of the step is built. Its record of this run is final3_hold/held.json; it is "
                "final2/held.json but for the time."
            ),
            "how_hold_py_was_run": (
                "Through final3_hold/run_hold.py, which loads final2/hold.py as it stands and sets one thing "
                "otherwise: the record is written into final3_hold and not beside the script. So "
                "final2/held.json was not written over. The text that was held is final2/text_of_step_0.md."
            ),
            "the_four_files_of_rulings_by_sha256sum": {
                "RULINGS_OF_THE_COORDINATOR_0959.md": sha256_of(STEP / "RULINGS_OF_THE_COORDINATOR_0959.md"),
                "RULINGS_OF_THE_COORDINATOR_1045.md": sha256_of(STEP / "RULINGS_OF_THE_COORDINATOR_1045.md"),
                "RULINGS_OF_THE_COORDINATOR_1207.md": sha256_of(STEP / "RULINGS_OF_THE_COORDINATOR_1207.md"),
                "RULINGS_OF_THE_COORDINATOR_1402.md": sha256_of(STEP / "RULINGS_OF_THE_COORDINATOR_1402.md"),
            },
            "where_each_stands_in_the_text": {
                "the head": "name and digest of each: lines 13 to 20 (the digests on lines 14, 16, 18 and 20)",
                "2.5": "name and digest of each: lines 419 to 422",
                "0.1": "the names of all four: line 72; no digest",
                "9.1": "the names of all four: line 1377; no digest",
                "0.4": (
                    "NO name and NO digest of a file of rulings stands in 0.4 (lines 162 to 221). 0.4 says "
                    "'Thirty-eight rulings stand in four files (named at the head of this text)' (line 164), "
                    "gives the rulings of each file by their numbers (lines 164 to 169) and has rows 34 to 38 "
                    "(lines 217 to 221). It was so for the three files before. So each file is found in 0.4 "
                    "by its rulings alone."
                ),
            },
            "the_only_new_digest_in_the_text": "67dc0388ea35418dccb3149ad6f52e1907ed0f0a3a3355bf055a7ee28cf3f683 "
            "(the fourth file of rulings); the 33 digests of before all stand.",
        },
        "the_difference": {
            "how": "diff -d -U 3 of the text before against the text now: final3_hold/difference_mine.txt",
            "held_against": "final2/difference_settled.txt: the same line for line, but for the two head lines "
            "(mine carry the paths as I gave them and the times of the files)",
            "hunks": hunks,
            "lines_that_went": len(went),
            "lines_that_came": len(came),
            "named_changes_of_the_sixth_file": len(new),
            "their_kinds": {
                kind: sum(1 for c in new if c["kind"] == kind)
                for kind in ("finding", "followed through", "ruling", "own reading")
            },
            "the_text_before_with_the_45_changes_and_the_two_clock_lines_is_the_text_now_to_the_byte": True,
            "the_103_named_changes_before_are_those_that_the_two_readers_read": True,
            "changed_lines_in_a_named_change": len(went) + len(came) - 4,
            "changed_lines_in_no_named_change": 4,
            "every_named_change_owns_a_changed_line": True,
            "line_by_line": "final3_hold/work/changed_lines.json: each of the 175 changed lines with its named change",
            "change_by_change": by_change,
        },
        "changed_lines_by_the_clock": [
            {
                "where": "the head, Status, line 3",
                "old_words": "**Status.** Written 2026-12-06 12:52:14 (UTC; the clock was read in the command that put this",
                "new_words": "**Status.** Written 2026-12-06 14:35:29 (UTC; the clock was read in the command that put this",
                "why": "For no finding and no ruling. apply.py fills the time of writing from the clock when it "
                "makes the text (rule 10 of 0.3). The text was made at that time: the file has it. Nothing to settle.",
            },
            {
                "where": "10.4, the last paragraph, line 1616",
                "old_words": "11.9 GB (of 10^9 bytes, the unit of the floor) were free at 12:52:14 UTC on 6 December 2026",
                "new_words": "11.7 GB (of 10^9 bytes, the unit of the floor) were free at 14:35:29 UTC on 6 December 2026",
                "why": "For no finding and no ruling. apply.py reads the free disk with the clock in one command "
                "(final2/filled_in.json: 11.746566144). Nothing to settle.",
            },
        ],
        "findings_carried": [
            {
                "reader": reader,
                "finding": number,
                "carried": carried,
                "where": where,
                "what_is_missing": "nothing",
                "its_words": words,
                "named_changes": changes,
            }
            for reader, number, carried, words, where, changes in FINDINGS
        ],
        "the_readers_words_in_short": (
            "Of the 29 changed passages of a finding, 7 have the reader's words and nothing else (carried 2; "
            "the third change of carried 4; second builder 9, 10, 17, 22 and 25). 22 have the reader's words "
            "and a bracket that names the ruling which takes the finding ('ruling 34', '36' or '37'); no "
            "bracket stands inside fixed words. No other word of a reader is changed. One is fitted in its "
            "place (second builder 7). The record says each of these (final2/settled.json)."
        ),
        "rulings": [
            {"ruling": ruling, "holds": holds, "what_is_wrong": wrong} for ruling, holds, wrong in RULINGS
        ],
        "changed_lines_for_nothing": [],
        "changed_lines_for_nothing_in_words": (
            "None. Of the 175 changed lines, 171 stand in the 45 named changes: 29 changes are for a finding, "
            "7 hold the fourth file of rulings as the three before it, 5 mend a sentence that a finding made "
            "untrue (2.3 twice, 11.1 three times), 3 make whole a sentence that a finding left short (the rows "
            "of the gate and of LOG.md in 9.1; step 12 of 11.3), and 1 is for ruling 38 (10.4). The 4 other "
            "lines are the two lines that the clock fills, before and now (changed_lines_by_the_clock)."
        ),
        "sentences_left_untrue": [
            {
                "where": "0.4, the table of the rulings, row 34, its last cell (line 217); written by named "
                "change 108, rulings-table-34-to-38",
                "old_words": PROPOSED_OLD,
                "new_words": PROPOSED_NEW,
                "why": (
                    "The row says that the fourth file of rulings is named in 0.4. It is not: no name and no "
                    "digest of a file of rulings stands in 0.4, whose first paragraph says that the four "
                    "files are 'named at the head of this text'. The name stands at the head (line 19), in "
                    "0.1 (line 72), in 2.5 (line 422) and in 9.1 (line 1377); the digest at the head (line "
                    "20) and in 2.5 (line 422)."
                ),
                "how_grave": (
                    "A word, in a cell that says where a ruling is carried. No rule, number or digest hangs "
                    "on it, and nothing is built from it. It is the only thing I list. The coordinator can "
                    "settle it with the one named change below, or rule that the clause stands as it is; "
                    "then the text is fixed with the digest that it has now."
                ),
                "as_a_named_change": "final3_hold/proposed_change_for_row_34.txt: one block in the form of the "
                "files changes_*.txt. apply.py's own reader takes it. Its old words stand exactly once in the "
                "text now (line 217), and only that line would change. The same words stand in the NEW part "
                "of named change 108, on line 76 of final2/changes_6_the_two_readers.txt, if the clause is "
                "to be mended there.",
                "the_record_has_the_same_slip": "final2/settled.json, under rulings, R34: 'by its name in 0.1, "
                "0.4 and 9.1'. Elsewhere the same record has it right: 'the_fourth_file_of_rulings', "
                "'where_the_text_holds_it': '0.4 (the first paragraph and rows 34 to 38)'.",
            }
        ],
        "searched_and_found_true": [
            {
                "for": "second builder 13: 'Every script' is started by the runner",
                "sentences": "11.1, first paragraph (lines 1624 to 1628): 'Every script ... is started by the "
                "runner of point 2 under the guard' stands, and the next sentence names who is not: the runner "
                "itself, start_run.sh ('which the runner does not start') and the watcher. Point 2 (line 1631): "
                "'every process of the step that runs under the guard (the two of point 12 have none)'. 2.3 "
                "(lines 366 to 367): 'every process that it starts'. 11.2 (line 1754) and 10.3 (line 1565) say "
                "that start_run.sh, the command that starts a training, starts it; point 12 says how: it has "
                "the runner start train_step0.py. 10.4 (line 1614), 2.4 (line 383) and the rest of point 2 "
                "(lines 1637 to 1643) speak of what the runner starts.",
                "found": "None says that the runner starts start_run.sh or the watcher. Nothing left untrue.",
            },
            {
                "for": "second builder 3: which roles may read LOG.md",
                "sentences": "2.3: the row of the role gate (line 353: every file of the step's folder but "
                "sealed/), the sentence below the table (lines 357 to 359), the runner (line 361). 14.1, point "
                "7, speaks of eyes.json and looks.json alone.",
                "found": "No sentence keeps LOG.md from a role. Nothing left untrue.",
            },
            {
                "for": "second builder 4 and 5: how often stops_step0.py and moves_step0.py are run",
                "sentences": "stops_step0.py: the head of section 7 (lines 1094 to 1096: 'by a script, before the "
                "second call of the gate'), 11.1, point 8, 11.2, point 8 (lines 1804 to 1805), 11.3, step 7. "
                "moves_step0.py: 6.2 (lines 943 to 945), 6.4 (lines 999 to 1002 and 1015), 6.5 (lines 1058 to "
                "1061), 11.1, point 11, 11.2 (lines 1768 and 1818 to 1819), 11.3, steps 8 and 11.",
                "found": "No sentence says that either is run once. 6.4 and 6.5 had the call on the two looks of "
                "the rehearsal before; point 11 now says that there are two calls. Nothing left untrue.",
            },
            {
                "for": "second builder 7: 'called three times' against a call that is made again",
                "sentences": "11.2, first sentence (line 1750) and its new second paragraph; 9.1, the row of the "
                "gate (line 1390, followed through); 0.4, row 25; 10.1, the last row ('the gate in its three "
                "calls'); 10.3 ('That line comes twice', line 1573); 11.2, point 14 ('held twice', line 1858); "
                "11.3, steps 3, 8 and 9; 14.1, point 2.",
                "found": "In the reader's own words a call has makings: the calls stay three and the lines two, "
                "and a making again, or a line written anew, is one of them once more. Nothing left untrue.",
            },
            {
                "for": "second builder 9: what result_step0.py reads",
                "sentences": "11.1, point 14 (lines 1697 to 1702); 2.3, the role gate (line 353: 'the originals "
                "and the texts of this section, to take their digests'); 11.2 (lines 1766 to 1770); 9.2 (lines "
                "1410 to 1411); 11.3, step 12.",
                "found": "The role already let it read the originals. No other sentence says what it reads. "
                "Nothing left untrue.",
            },
            {
                "for": "second builder 17 and carried 3: 'from both scorers'",
                "sentences": "6.5, Sealed (lines 1026 to 1027); 6.2 (lines 908 to 910, 919 to 924, 935 to 949); "
                "6.5 (lines 1049 to 1051: the moves, the spreads and m are formed from the first scorer); 11.1, "
                "point 10; 9.1, the row of sealed/.",
                "found": "No sentence says that the second scorer writes a mean. Nothing left untrue.",
            },
            {
                "for": "second builder 19: where the marks of the looks stand",
                "sentences": "6.2 (lines 947 to 949: kept for the two ends, removed for the other looks once both "
                "scorers have written); 6.5 (lines 1029 to 1030); 10.4 (line 1595: four looks of 16 volumes; "
                "line 1600: the two ends at the end); 11.1, point 10 (lines 1677 to 1678); 6.3 (line 969: 'made "
                "by another process, looks_step0.py').",
                "found": "Look by look, at most the marks of the two ends and of one more look stand at once; "
                "10.4 counts four. 6.3 says that a look is made by another process than the training, which "
                "stays so. Nothing left untrue.",
            },
            {
                "for": "the fourth file of rulings",
                "sentences": "No 'three files', 'all three' or 'thirty-three' of the rulings is left: the head, "
                "0.1, 0.4, 2.5 and 9.1 say four files and thirty-eight rulings.",
                "found": "One clause of row 34 is not exact: sentences_left_untrue.",
            },
        ],
        "what_did_not_move": [
            {
                "rule": "only arm R is trained, in two runs of 8,000 and 16,000 steps with training seed 90, and "
                "three rehearsals of 200 steps with seed 91",
                "moved": False,
                "held": "0.3, section 1, 3.2, 6.1, 6.3 and 6.4 are line for line those of the text before; in "
                "0.4 the two points on rulings 6 and 1 are untouched; in the table of the changed copies in 2.3 "
                "only the row of places.py changed, by one clause, and the row of train.py is as it was. No line that came holds 8,000, 16,000, 90 or 91 as a "
                "number of a run. The changed lines that speak of a training say who starts it (11.1, "
                "points 2 and 12; 2.3), which making of a call covers it (11.2), what the gate holds of the "
                "rehearsal (11.2, point 11: 'step 200' is the last kept weights of run A) and that the free "
                "memory is read once more.",
            },
            {
                "rule": "no rule without learning is scored on a package eye",
                "moved": False,
                "held": "Section 1, 4.3 and 4.4 are untouched. 9.4, first point, has four words more, 'with "
                "their two bounds', as 4.4 had them: the bounds are numbers of the maker's table and no score.",
            },
            {
                "rule": "nothing printed or written is a difference between two arms or between an arm and a rule",
                "moved": False,
                "held": "No changed line speaks of a second arm or of a rule beside R. 9.4, its fourth point, is "
                "untouched.",
            },
            {
                "rule": "no level of R's U or L on a development eye stands outside the sealed folder",
                "moved": False,
                "held": "6.5 'Nothing else', 9.2 'The result holds no level of R' and 9.4 are untouched but for "
                "the first point of 9.4. The changes that touch it bind more: the names that a scorer writes "
                "go into sealed/ (6.2), means come from the first scorer and lie in sealed/ (6.5), and what "
                "was printed after the third call is searched once more (11.1, 11.2, 9.2, 11.3). What the "
                "first call of the program of the moves writes is what 6.4 asks, which holds no value. "
                "Section 13, point 14, tells a limit whole and adds no output.",
            },
            {
                "rule": "no seed of 444001 to 444999 is touched",
                "moved": False,
                "held": "3.2 'Not touched', 9.4 and 11.1, point 3, are untouched; no changed line holds a number "
                "of the range. In 11.2, point 12, the search is as it was. One clause of 'What a hit means' "
                "is narrower, as ruling 37 has it: a command line stops the step where it is one of a process "
                "of the step; the command lines of other processes of the machine, which started.json and "
                "beside.log hold, are listed and stop nothing. The test of 11.1 says the same.",
            },
            {
                "rule": "no seed, no list of eyes, no threshold, no number of a rule and no bound moves",
                "moved": False,
                "held": "3.1, 3.2, 7.1, 7.2, 7.3 and 8.1 are the same line for line: no difference to list. So "
                "are the whole of section 3, 4, 5, 6.1, 6.3, 6.4 and 12, and 14. Every number that stands in "
                "the two texts was counted: what stands more or less often now are numbers of rulings, of "
                "sections and of points, the name and the digest of the fourth file, the times of the clock "
                "and of the reader's example, 'step 200', the 0 and the 1 of the bound in section 13, '11.7' for '11.9' GB, and '4' for '2 to 3' MB. The "
                "bound of 600 MB and the floors of 8, 8.1 and 8.3 GB stand as they were.",
            },
            {
                "rule": "the three fixed sentences of 8.2 stay word for word",
                "moved": False,
                "held": "The table of 8.2, with its three fixed sentences, is word for word that of the text "
                "before, and so are the two sentences that the result gives in every case. In section 8 one paragraph changed and no "
                "other word: 'or if the two scorers disagree at an end' became 'or if the program of the "
                "moves formed no move (11.1, point 11: a tie that does not hold, two scorers that disagree "
                "at a look or at an end, a sealed file with another digest)', and '(ruling 37)' stands after "
                "'with the reason'. The case of before lies within the new one. 8.1 and 8.3 are untouched.",
            },
            {
                "rule": "7.4 stops as before",
                "moved": False,
                "held": "The fifteen lines of 7.4 and its first paragraph are untouched; one paragraph came "
                "after the list (ruling 36).",
            },
        ],
        "numbers": [
            {
                "what": "the words and the lines of the text",
                "found": f"{len(before.split()):,} words and {before.count(chr(10)):,} lines before; "
                f"{len(now.split()):,} words and {now.count(chr(10)):,} lines now",
                "right": True,
            },
            {
                "what": "10.1, the rows of the hours",
                "found": "The twelve rows of the table are those of the text before. The eleven parts add up to "
                "3.34 to 4.73 hours; the text says 3.3 to 4.7, in the table and in the sentence for the owner.",
                "right": True,
            },
            {
                "what": "10.2",
                "found": "Untouched. 24,000 steps at 1.67 and 1.94 s are 11.13 and 12.93 hours ('11.1 to 12.9'); "
                "5.9 / 2.3 and 6.5 / 2.3 are 2.57 and 2.83 ('2.6 to 2.8'); the looks 1.17 to 1.71 ('1.2 to "
                "1.7'); the scenes 0.21 to 0.67 ('0.2 to 0.7'); the whole 13.72 to 17.35 by my arithmetic "
                "('13.7 to 17.3', 'about 14 to 17').",
                "right": True,
            },
            {
                "what": "10.4, the rows of the disk",
                "found": "The eight rows of the table are those of the text before. The seven parts add up to 383 "
                "to 483 MB ('about 380 to 480'). scratch/: 92.4 to 108 MB for the twelve, 100.1 to 117 with one "
                "second growth. sealed/: 11.9 to 29.8 MB for four looks, 6.4 to 15.4 for the two ends. At its "
                "fullest 448 to 538 MB before copies and records, at most about 556 MB with them and with the "
                "files written before the step: below 600.",
                "right": True,
            },
            {
                "what": "10.4, the one sentence that moved: 'add about 4 MB'",
                "found": f"The step's folder holds {folder_kb:,} kB by du when this record is written, all of it "
                "written before the step is built. 'About 4 MB' is right; 'about 2 to 3' no longer was.",
                "right": True,
            },
            {
                "what": "10.4, the free disk",
                "found": f"The text has 11.7 GB at 14:35:29 UTC (filled_in.json: 11.746566144). "
                f"{free:.2f} GB are free when this record is written. The floor is 8 GB.",
                "right": True,
            },
            {
                "what": "the page for the owner in final2/settled.json",
                "found": f"{len(page.split())} words, so at most 250. It is the page of the record that the two "
                "readers read, unchanged. Its numbers are the text's: 22 eyes (section 1), six eyes counted "
                "again (5.2), 8,000 and 16,000 steps (6.1), 3.3 to 4.7 machine hours and half a day of "
                "building (10.1), about 14 to 17 hours without priority (10.2), about 0.05 (8.1, 8.2) and "
                "0.03 (8.1).",
                "right": True,
            },
            {
                "what": "section 13, point 14: the bound from both sides (second builder 23)",
                "found": "A move is a look less the end of the short run, and a score lies from 0 to 1. With a "
                "largest fall f the look is the end less f and not under 0, so the end is at least f. With a "
                "largest rise r the look is the end and r and not above 1, so the end is at most 1 less r. "
                "The sentence is right.",
                "right": True,
            },
            {
                "what": "the counts of the record",
                "found": "final2/settled.json says 148 named changes, 45 of them new (29 for a finding, 15 "
                "followed through, 1 for a ruling), 36 hunks, 54 lines that went and 121 that came, 34 "
                "digests, and a bracket in 22 of the 29 changed passages. I count the same.",
                "right": True,
            },
        ],
        "not_checked": [
            "Whether a changed passage can be built to the letter. That was the second builder's question, and "
            "ruling 38 ends the reading. I read the text once, to find the sentences that the changes could "
            "make untrue, and looked for nothing else.",
            "What the two readers say they know from code: that the byte copy of the second scorer writes no "
            "mean, and what the seconds of the first scan of a field hold. I opened no code of 3D-1.",
            "The 103 named changes of before. They are byte for byte those that the two readers read; I did not "
            "read them again.",
            "The rows of 10.1 and 10.4 that no change touched: added up as the text states them, not worked out "
            "again from the queue log or from cost.json.",
            "One thing that the first reader passed and no finding took: whether the guard lets the gate read "
            "/proc/meminfo. No change speaks of it, and I did not follow it.",
            "The register, and whether its entries are made: that is done when the text is fixed.",
            "final2/apply.json, final2/changed_passages.md and final2/difference.txt, the record of all 148 "
            "changes against the text of final/: I held only that apply.json names the digest of the text now.",
        ],
        "what_i_read_and_ran": [
            "Read whole: the fourth rulings; the four findings and the one change for nothing of "
            "final2_check_carried/check.json; the 26 findings of final2_check_builder/check.json; "
            "final2/changes_6_the_two_readers.txt (45 changes); the difference (455 lines); the text now, all "
            "2,124 lines; apply.py and hold.py; the heads of make_record.py and make_settled.py. Read in "
            "parts: final2/settled.json; the coordinator's word of 11:34.",
            "Ran, all read only but for what is written into final3_hold: sha256sum on the two texts, on the "
            "four files of rulings and on the files of the record; apply.py --again; hold.py, through "
            "final3_hold/run_hold.py; diff -d -U 3; grep on the text; ls, stat, wc, du and df on the step's "
            "folder; and "
            "five small scripts in final3_hold/work (held_changes.py, held_words.py, held_sections.py, "
            "held_numbers.py, held_lines.py).",
            "Written, into final3_hold alone: held.json (by hold.py), run_hold.py, difference_mine.txt, "
            "proposed_change_for_row_34.txt, work/ and this record. Every time in them was read from the "
            "clock by the command that wrote it. The scripts and the proposed change were written by shell "
            "commands; no file name was refused.",
            "Not done: nothing of the step was built, no eye was grown, no volume made, nothing trained or "
            "scored. No closed folder was opened, listed or searched, and none of the three closed files was "
            "opened. No file outside final3_hold was written or changed.",
        ],
        "for_the_coordinator": [
            "One change is listed, of one clause: row 34 of the table of 0.4 (line 217) says that the fourth "
            "file of rulings is named in 0.4, and it is not. Old words: '" + PROPOSED_OLD + "' New words: '"
            + PROPOSED_NEW + "' A word; no rule, number or digest hangs on it. If the clause is ruled to stand, "
            "the text can be fixed as it is.",
            "The four digests of the files of rulings stand at the head (lines 14, 16, 18 and 20) and in 2.5 "
            "(lines 419 to 422), each the digest of its file by sha256sum. In 0.4 stands no digest and no name "
            "of a file: 0.4 says 'four files (named at the head of this text)'. It was so for the three files "
            "before.",
            "The block of the change is final3_hold/proposed_change_for_row_34.txt. A new block needs its label "
            "under a ruling in record_said.py, or make_settled.py stops. The clause can also be mended in the "
            "NEW words of named change 108 (line 76 of final2/changes_6_the_two_readers.txt), which needs no "
            "change of a script. record_said.py has the same slip on its lines 498 and 707 ('by its name in "
            "0.1, 0.4 and 9.1'). Either way apply.py makes the text with a new time and a new digest, and "
            "hold.py and the two records are made again.",
            "Of the 175 changed lines, 171 stand in the 45 named changes and 4 are the two lines that the clock "
            "fills, before and now: the time of writing and the free disk.",
            "22 of the 29 changed passages of a finding carry a bracket that names the ruling beside the "
            "reader's words; second builder 7 stands as a paragraph of its own. The record says both.",
            "As ruling 34 joined carried 4 and second builder 8, 11.1 and 9.2 say that the result searches what "
            "every process after the third call printed, and 11.2 names the looks, both scorers and the "
            "program of the moves. The first holds the second.",
            "hold.py was run through final3_hold/run_hold.py, so that final2/held.json was not written over.",
        ],
        "what_was_held": {
            "final2/changes_6_the_two_readers.txt": sha256_of(FINAL2 / "changes_6_the_two_readers.txt"),
            "final2/settled.json": sha256_of(FINAL2 / "settled.json"),
            "final2/difference_settled.txt": sha256_of(FINAL2 / "difference_settled.txt"),
            "final2_check_carried/check.json": sha256_of(STEP / "final2_check_carried" / "check.json"),
            "final2_check_builder/check.json": sha256_of(STEP / "final2_check_builder" / "check.json"),
            "RULINGS_OF_THE_COORDINATOR_1402.md": sha256_of(STEP / "RULINGS_OF_THE_COORDINATOR_1402.md"),
        },
    }
    if len(record["findings_carried"]) != 30:
        raise SystemExit("Not thirty findings.")
    out = HOLD / "hold.json"
    out.write_text(json.dumps(record, indent=1) + "\n")
    print(json.dumps({"written_utc": record["written_utc"], "file": str(out), "bytes": out.stat().st_size,
                      "verdict": record["verdict"], "folder_kb": folder_kb, "free_gb": round(free, 2)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
