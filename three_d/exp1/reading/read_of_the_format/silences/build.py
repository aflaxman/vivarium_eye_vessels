"""Write the read of the twenty silences and of FORMAT.md, part 2: ``the_twenty.md`` and
``findings.txt`` beside this file and ``silences.json`` one folder up. Every quoted
sentence is searched in its file first; nothing is written while one is not found."""

from __future__ import annotations

import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import content_findings
import content_twenty
import quotes

HERE = Path(__file__).resolve().parent
RESULT = HERE.parent / "silences.json"
KINDS = (
    "easier than the text",
    "harder than the text",
    "other than the text",
    "left out",
    "a silence taken the easier way",
    "a silence that is none",
    "a silence not listed",
    "a fault of names or numbers",
)
FIXED = ("protocol", "addendum 1", "addendum 2")


def cited(keys: list[str]) -> list[dict[str, str]]:
    return [quotes.cited(key) for key in keys]


def lines_of(found: list[dict[str, str]], mark: str = "  ") -> list[str]:
    return [f'{mark}{one["file"]}, {one["section"]}: "{one["words"]}"' for one in found]


def the_twenty(tie: dict[str, str]) -> str:
    out = [
        "# The twenty listed silences, one by one",
        "",
        "Held against the three fixed texts (protocol version 2, addendum 1, addendum 2) and",
        "against `records/FORMAT.md`, part 2. Every sentence in quotation marks was searched in",
        "its file before it was written here (`quotes.py`). Every example is made up by hand;",
        "no score of any method was made, printed or read. The arithmetic of the examples",
        "stands in `examples.json`.",
        "",
        f'The tie rule ({tie["file"]}, {tie["section"]}): "{tie["words"]}"',
        "",
        "For each place: (a) is the text silent or two-way there; (b) which reading is the",
        "harder on an example, and whether the reading taken matches; (c) whether a word, a",
        "call of seeds 3 and 4 or a sentence depends on it; (d) a third reading.",
        "",
    ]
    for one in content_twenty.TWENTY:
        out += [f'## {one["number"]}. {one["title"]}', "", "The file:"]
        out += lines_of(cited(one["listed"] + one["format"]), "- ")
        out += ["", "The texts:"]
        out += lines_of(cited(one["texts"]), "- ")
        out += [
            "",
            f'(a) {one["silent"]}',
            "",
            f'(b) Example. {one["example"]} The harder: {one["harder"]} Does the reading '
            f'taken match? {one["matches"]}',
            "",
            f'(c) {one["depends"]}',
            "",
            f'(d) A third reading: {one["third"]}',
            "",
            f'Verdict: {one["verdict"]}',
            "",
        ]
    return "\n".join(out)


def findings_text(tie: dict[str, str]) -> str:
    out = [
        "THE FINDINGS OF THE READ OF FORMAT.md, PART 2, AND OF SILENCES.md",
        "",
        "Held against the three fixed texts. Every sentence in quotation marks was searched",
        "in its file before it was written here. Every example is made up by hand.",
        "",
        f'The tie rule ({tie["file"]}, {tie["section"]}): "{tie["words"]}"',
        "",
    ]
    for one in content_findings.FINDINGS:
        out += [f'FINDING {one["number"]}. {one["title"]}', "", f'Place: {one["place"]}']
        out += lines_of(cited(one["format"]))
        out += ["The texts:"]
        out += lines_of(cited(one["texts"]))
        out += [
            f'Kind: {one["kind"]}',
            f'Which word, and in which direction: {one["word"]}',
            f'A made-up example: {one["example"]}',
            f'Why: {one["reason"]}',
            f'The change proposed: {one["change"]}',
            "",
        ]
    out += ["HELD AND FOUND AS THE TEXT", ""]
    out += [
        f'- {one["place"]}: as the text ({one["text"]}).' for one in content_findings.HELD
    ]
    out += ["", "WHAT FORMAT.md, PART 2, DECIDES: THE SENTENCE OF THE TEXTS, OR NONE", ""]
    out += [
        f'- {one["what"]}. The sentence: {one["sentence"]} The readings: {one["readings"]} '
        f'Example: {one["example"]} The harder: {one["harder"]} Taken: {one["taken"]}'
        for one in content_findings.ASKED_OF_PART_2
    ]
    out += ["", "PART 1.7 OF THE FORMAT AND THE LIST FOR THE COORDINATOR IN records.json", ""]
    out += [
        f'- {one["point"]}. Asked of: {one["asked_of"]}. The text: {one["text"]}. '
        f'What is taken from where: {one["takes"]}'
        for one in content_findings.PART_3
    ]
    out += ["", "THE FOUR PLACES WITH TWO READINGS (FORMAT.md 2.8)", ""]
    out += [f"- {line}" for line in content_findings.PART_4["the_four"]]
    out += ["", "Is there a fifth place?", ""]
    out += [f"- {line}" for line in content_findings.PART_4["a_fifth_place"]]
    out += ["", "FOR THE COORDINATOR", ""]
    out += [f"- {line}" for line in content_findings.FOR_THE_COORDINATOR]
    out += ["", "NOT CHECKED", ""]
    out += [f"- {line}" for line in content_findings.NOT_CHECKED]
    return "\n".join(out) + "\n"


def held_the_arithmetic() -> None:
    """The one example that is not in ``examples.json``: silence 2, the third reading."""
    by_binary = Fraction(0.63) - Fraction(0.61)
    assert by_binary > Fraction("0.02") and by_binary > Fraction(0.02)
    assert Fraction("0.63") - Fraction("0.61") == Fraction("0.02")
    assert 0.63 - 0.61 > 0.02 and 0.82 - 0.8 < 0.02


def main(written: str) -> int:
    missing = quotes.found()
    if missing:
        print("not found in their files:", missing)
        return 1
    assert all(one["kind"] in KINDS for one in content_findings.FINDINGS)
    assert all(
        any(quotes.Q[key][0] in FIXED for key in one["texts"])
        for one in content_findings.FINDINGS
    )
    held_the_arithmetic()
    tie = quotes.cited("tie")
    (HERE / "the_twenty.md").write_text(the_twenty(tie))
    (HERE / "findings.txt").write_text(findings_text(tie))
    twenty = [
        {
            **{key: one[key] for key in ("number", "title")},
            "the_file": cited(one["listed"] + one["format"]),
            "the_texts": cited(one["texts"]),
            "a_silent_or_two_way": one["silent"],
            "b_example": one["example"],
            "b_the_harder": one["harder"],
            "b_does_the_reading_taken_match": one["matches"],
            "c_does_a_word_a_call_or_a_sentence_depend_on_it": one["depends"],
            "d_a_third_reading": one["third"],
            "verdict": one["verdict"],
        }
        for one in content_twenty.TWENTY
    ]
    findings = [
        {
            "number": one["number"],
            "title": one["title"],
            "place": one["place"],
            "the_words_of_the_format_or_of_the_silences": cited(one["format"]),
            "the_texts": cited(one["texts"]),
            "kind": one["kind"],
            "which_word_and_direction": one["word"],
            "a_made_up_example": one["example"],
            "why": one["reason"],
            "the_change_proposed": one["change"],
        }
        for one in content_findings.FINDINGS
    ]
    places = (
        len(content_findings.HELD)
        + sum(len(one["listed"]) for one in content_twenty.TWENTY)
        + 6
        + len(content_findings.PART_3)
        + len(content_findings.PART_4["the_four"])
    )
    files = [HERE / name for name in ("the_twenty.md", "findings.txt", "examples.json")]
    files += [HERE / name for name in ("examples.py", "quotes.py", "build.py")]
    files += [HERE / "content_twenty.py", HERE / "content_findings.py"]
    result = {
        "written": written,
        "result_file": str(RESULT),
        "the_tie_rule": tie,
        "what_was_read": {
            "reading/records/FORMAT.md": hashlib.sha256(
                quotes.FILES["FORMAT"].read_bytes()
            ).hexdigest(),
            "reading/records/SILENCES.md": hashlib.sha256(
                quotes.FILES["SILENCES"].read_bytes()
            ).hexdigest(),
            "protocol/protocol.md": hashlib.sha256(
                quotes.FILES["protocol"].read_bytes()
            ).hexdigest(),
            "protocol/addendum_1.md": hashlib.sha256(
                quotes.FILES["addendum 1"].read_bytes()
            ).hexdigest(),
            "protocol/addendum_2.md": hashlib.sha256(
                quotes.FILES["addendum 2"].read_bytes()
            ).hexdigest(),
        },
        "in_three_sentences": (
            "Of the twenty listed silences eleven are taken as the tie rule asks or carry "
            "no weight, five are decided by the texts in whole or in part (3, 6 (a), 12 for "
            "S3, 17, 20), in two a word can depend on the choice and a third reading "
            "exists (1, 2), one is other than addendum 1 (8), and of the five parts of 11 "
            "four are the harder reading and (d) is the easier. Four places let a pass be earned where "
            "a reading of the texts that is at least as good gives none: a row that fails by "
            "the other reading of a two-way place can call seeds 3 and 4 and end as a pass "
            "(S4, S5), the half of S4-K that did not call takes its word from five seeds, a "
            "score of S2 that is 'not read' calls, and the tests run on two seeds where a "
            "run is missing. One more is the queue's: an arm that was trained again gets "
            "its seeds 3 and 4 at 4,000 steps only, so a row read at 2,000 steps can call "
            "them and never read them."
        ),
        "places_read": places,
        "how_the_places_are_counted": (
            "the places held and found as the text, the twenty silences with the five "
            "parts of 11, the six findings on places that are not among the twenty (3, 4, "
            "5, 7, 8, 9), the points of 1.7 and of the list for the coordinator, and the "
            "four places of 2.8"
        ),
        "findings_that_would_change_a_word": 4,
        "which_findings_change_a_word": (
            "1 (S4, S5), 2 (S4-K), 3 (S2) and 4 (any row): on the example of each the word "
            "by the format as written and the word by the change proposed differ. 11 and 12 "
            "can change a word at an edge and propose words of SILENCES.md only; 14 is a "
            "word of S2x that is other than section 6 and is left; 5 changes a sentence."
        ),
        "the_twenty": twenty,
        "findings": findings,
        "held_and_found_as_the_text": content_findings.HELD,
        "what_part_2_decides_and_the_sentence_of_the_texts": content_findings.ASKED_OF_PART_2,
        "part_1_7_and_the_list_for_the_coordinator": content_findings.PART_3,
        "the_four_places_with_two_readings": content_findings.PART_4,
        "for_the_coordinator": content_findings.FOR_THE_COORDINATOR,
        "not_checked": content_findings.NOT_CHECKED,
        "refused_by_a_safeguard": "nothing was refused",
        "files": [str(path) for path in files],
    }
    RESULT.write_text(json.dumps(result, indent=1))
    print(f"{len(twenty)} silences, {len(findings)} findings, {places} places; {RESULT}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
