"""Write the record of the settling after the fourth rulings.

The text as the two readers of ruling 33 read it is kept to the byte in
``as_the_two_readers_read_it/``. This script holds the new text against it: it writes the
unified difference of the two (``difference_settled.txt``) and ``settled.json``, which gives
for each of the thirty findings of the two readers its named changes with their old and their
new words, the sentences that were followed through, where rulings 34 to 38 are carried, and
what was found of the hours and the disk.

It reads what the other scripts of this folder wrote (the text, ``changes.json``,
``filled_in.json``, ``held.json``, ``apply.json``) and the words of ``record_said.py``. It
runs ``apply.py --again``, ``diff`` and ``du``. Outside this folder it reads two files, the
two readings (``../final2_check_carried/check.json`` and ``../final2_check_builder/check.json``),
to hold the words that each reader gives against the text. It writes into this folder alone.
Its time is read from the clock.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # with -I the folder of a script is not on the path

import record_said as said  # noqa: E402

STEP = HERE.parent
KEPT = HERE / "as_the_two_readers_read_it"
BEFORE = KEPT / "text_of_step_0.md"
NEW = HERE / "text_of_step_0.md"
SHA_BEFORE = "f8149eca02701dcbaafec2dc03563894efdc62fe1984e68a094d38f5ac5b3316"
THE_NEW_FILE = "changes_6_the_two_readers.txt"
NAMED_CHANGES_BEFORE = 103
A_RULING_IN_BRACKETS = re.compile(r"rulings?\s+(?:\d+\s+and\s+)?3[4-8]")
READINGS = {
    "carried": STEP / "final2_check_carried" / "check.json",
    "second builder": STEP / "final2_check_builder" / "check.json",
}
# how the text names a ruling of the fourth file beside a reader's words, and what stands
# there without it
BRACKETS = (
    (" (ruling 34)", ""),
    (" (ruling 36)", ""),
    (" (ruling 37)", ""),
    ("; ruling 36)", ")"),
    ("; ruling 37)", ")"),
    (": ruling 37)", ")"),
    ("(rulings 30 and 36)", "(ruling 30)"),
    ("(rulings 25 and 34; 11.2)", "(ruling 25; 11.2)"),
)


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def flat(words: str) -> str:
    """Words without their line breaks."""
    return " ".join(words.split())


def the_readers_words(text: str) -> list[dict]:
    """Hold the words that each reader gives to put instead against the text. The brackets
    that name a ruling of the fourth file are taken out of the text first."""
    without = flat(text)
    for with_it, without_it in BRACKETS:
        without = without.replace(with_it, without_it)
    stand = []
    carried = json.loads(READINGS["carried"].read_text())["new_findings"]
    builder = json.loads(READINGS["second builder"].read_text())["findings"]
    if (len(carried), len(builder)) != (4, 26):
        raise SystemExit("The two readings do not have four and 26 findings.")
    two = flat(carried[1]["words_to_put_instead"]["new"])
    three = flat(carried[2]["words_to_put_instead"]["new"])
    four = [flat(change["new"]) for change in carried[3]["words_to_put_instead"]["if_yes"]]
    stand.append(
        {"reader": "carried", "finding": 1, "its_words": "change nothing in the text"}
    )
    stand.append({"reader": "carried", "finding": 2, "its_words": "word for word"})
    stand.append(
        {
            "reader": "carried",
            "finding": 3,
            "its_words": "not in the text: the words of second builder 17 carry it (ruling 34)",
        }
    )
    stand.append(
        {
            "reader": "carried",
            "finding": 4,
            "its_words": "the first and the third of its three changes word for word; in the "
            "place of the second, the words of second builder 8 (ruling 34)",
        }
    )
    if two not in without or three in without:
        raise SystemExit("Carried 2 or carried 3 does not stand as the record says.")
    if [words in without for words in four] != [True, False, True]:
        raise SystemExit("Carried 4 does not stand as the record says.")
    for number, finding in enumerate(builder, 1):
        words = flat(finding["words_to_put_instead"])
        if words in without:
            how = "word for word"
        elif all(part in without for part in re.split(r"(?<=[.;]) ", words)):
            how = "word for word, sentence by sentence, but not in one piece"
        else:
            raise SystemExit(
                f"The words of second builder {number} do not stand in the text."
            )
        stand.append({"reader": "second builder", "finding": number, "its_words": how})
    in_pieces = [entry["finding"] for entry in stand if "one piece" in entry["its_words"]]
    if in_pieces != [7]:
        raise SystemExit(
            f"Not in one piece: {in_pieces}; the record says second builder 7 alone."
        )
    return stand


def sections_of(text: str) -> dict[str, str]:
    """The text by its heads of the second and third level; what stands before the first
    head is the head of the text."""
    found: dict[str, list[str]] = {"the head of the text": []}
    name = "the head of the text"
    for line in text.split("\n"):
        if line.startswith(("## ", "### ")):
            name = line.lstrip("# ").strip()
            found[name] = []
        else:
            found[name].append(line)
    return {key: "\n".join(lines) for key, lines in found.items()}


def main() -> int:
    if sha256_of(BEFORE) != SHA_BEFORE:
        raise SystemExit("The kept text is not the text that the two readers read.")
    again = subprocess.run(
        [sys.executable, "-I", "-B", str(HERE / "apply.py"), "--again"],
        capture_output=True,
        text=True,
    )
    if again.returncode != 0:
        raise SystemExit(f"The text cannot be made again: {again.stdout}{again.stderr}")
    new_digest = sha256_of(NEW)
    held = json.loads((HERE / "held.json").read_text())
    record = json.loads((HERE / "apply.json").read_text())
    if held["sha256_of_the_text"] != new_digest:
        raise SystemExit("hold.py was run on another text: run it again.")
    if record["sha256_of_the_text"] != new_digest:
        raise SystemExit("make_record.py was run on another text: run it again.")
    earlier = json.loads((KEPT / "apply.json").read_text())
    if earlier["sha256_of_the_text"] != SHA_BEFORE:
        raise SystemExit("The kept record is not that of the text that the two readers read.")

    changes = json.loads((HERE / "changes.json").read_text())
    by_label = {change["label"]: change for change in changes}
    new = [change for change in changes if change["file"] == THE_NEW_FILE]
    if len(changes) - len(new) != NAMED_CHANGES_BEFORE:
        raise SystemExit("The changes before the new file are not 103.")
    if [change["number"] for change in new] != list(range(104, 104 + len(new))):
        raise SystemExit("The changes of the new file are not applied last.")
    kept_changes = json.loads((KEPT / "changes.json").read_text())
    if changes[:NAMED_CHANGES_BEFORE] != kept_changes:
        raise SystemExit("One of the 103 named changes is not as the two readers read it.")

    # the difference against the text that the two readers read: the smallest one (-d), with
    # three lines of context, as make_record.py makes its difference
    made = subprocess.run(
        [
            "diff",
            "-d",
            "-U",
            "3",
            "--label",
            str(BEFORE),
            "--label",
            str(NEW),
            str(BEFORE),
            str(NEW),
        ],
        capture_output=True,
        text=True,
    )
    if made.returncode != 1:
        raise SystemExit("diff found no difference, or failed.")
    difference = HERE / "difference_settled.txt"
    difference.write_text(made.stdout)
    lines = made.stdout.split("\n")
    removed = [
        line[1:] for line in lines if line.startswith("-") and not line.startswith("---")
    ]
    added = [
        line[1:] for line in lines if line.startswith("+") and not line.startswith("+++")
    ]
    hunks = sum(1 for line in lines if line.startswith("@@"))

    # every line that went stands in the old words of a new change, and every line that came
    # in its new words, but for the two lines that the clock fills
    filled = json.loads((HERE / "filled_in.json").read_text())
    earlier_filled = json.loads((KEPT / "filled_in.json").read_text())
    by_the_clock_now = [
        line for line in added if filled["WRITTEN"] in line or filled["FREE_TIME"] in line
    ]
    by_the_clock_before = [
        line
        for line in removed
        if earlier_filled["WRITTEN"] in line or earlier_filled["FREE_TIME"] in line
    ]
    old_lines = {line for change in new for line in change["old"].split("\n")}
    new_lines = {line for change in new for line in change["new"].split("\n")}
    # a change of a part of a long row of a table: the whole row is in the difference
    stray_removed = [
        line
        for line in removed
        if line not in old_lines
        and line not in by_the_clock_before
        and not any(change["old"] in line for change in new)
    ]
    stray_added = [
        line
        for line in added
        if line not in new_lines
        and line not in by_the_clock_now
        and not any(change["new"] in line for change in new)
    ]
    if stray_removed or stray_added:
        raise SystemExit(
            "A changed line stands in no named change of the new file:\n"
            + "\n".join(stray_removed + stray_added)
        )

    # the sections that changed
    before_sections = sections_of(BEFORE.read_text())
    now_sections = sections_of(NEW.read_text())
    if list(before_sections) != list(now_sections):
        raise SystemExit("The heads of the text changed.")
    changed_sections = [
        name for name in now_sections if before_sections[name] != now_sections[name]
    ]
    untouched_sections = [
        name for name in now_sections if before_sections[name] == now_sections[name]
    ]
    fixed_rows_of_8_2 = [
        line
        for line in now_sections["8.2 The fixed words (ruling 7)"].split("\n")
        if line.startswith("|")
    ]
    if fixed_rows_of_8_2 != [
        line
        for line in before_sections["8.2 The fixed words (ruling 7)"].split("\n")
        if line.startswith("|")
    ]:
        raise SystemExit("A fixed sentence of 8.2 changed.")

    # the thirty findings
    used: set[str] = set()
    findings = []
    for reader, finding, labels, taken, how in said.FINDINGS_OF_THE_TWO_READERS:
        used.update(labels)
        entry = {
            "reader": reader,
            "finding": finding,
            "changes": list(labels),
            "numbers_of_the_changes": [by_label[label]["number"] for label in labels],
            "where": [by_label[label]["place"] for label in labels],
            "taken": taken,
            "old_words": [by_label[label]["old"] for label in labels],
            "new_words": [by_label[label]["new"] for label in labels],
            "how_it_reads_now": how,
        }
        if not labels:
            entry["reason"] = how
        findings.append(entry)
    if len(findings) != 30:
        raise SystemExit(f"{len(findings)} findings, not thirty.")
    of_a_finding = {change["label"] for change in new if change["kind"] == "finding"}
    if of_a_finding - used or (used - of_a_finding):
        raise SystemExit(f"Findings and changes do not match: {sorted(of_a_finding ^ used)}")
    with_a_ruling_named = sorted(
        label
        for label in of_a_finding
        if len(A_RULING_IN_BRACKETS.findall(by_label[label]["new"]))
        > len(A_RULING_IN_BRACKETS.findall(by_label[label]["old"]))
    )
    if (len(with_a_ruling_named), len(of_a_finding)) != (22, 29):
        raise SystemExit(
            f"{len(with_a_ruling_named)} of {len(of_a_finding)} changed passages name their "
            "ruling; the record says 22 of 29."
        )

    followed = [
        {
            "change": change["label"],
            "number": change["number"],
            "where": change["place"],
            "follows": change["for"],
            "sentence_that_became_untrue": change["old"],
            "new_words": change["new"],
            "why": change["why"],
        }
        for change in new
        if change["kind"] == "followed through"
    ]
    rulings = []
    for ruling, where, labels in said.RULINGS:
        if ruling in ("R34", "R35", "R36", "R37", "R38"):
            rulings.append(
                {
                    "ruling": ruling,
                    "where_carried": where,
                    "changes": [label for label in labels],
                    "numbers_of_the_changes": sorted(
                        by_label[label]["number"] for label in labels
                    ),
                }
            )
    if [entry["ruling"] for entry in rulings] != ["R34", "R35", "R36", "R37", "R38"]:
        raise SystemExit("The five rulings are not all there.")
    under_a_ruling = {label for entry in rulings for label in entry["changes"]}
    lonely = [
        change["label"] for change in new if change["label"] not in used | under_a_ruling
    ]
    if lonely:
        raise SystemExit(f"A change stands under no finding and no ruling: {lonely}")

    # the hours and the disk
    worked = record["worked_out_again"]
    worked_before = earlier["worked_out_again"]
    rows_now = [(row["part"], row["the_text_has"]) for row in worked["hours"]["part_by_part"]]
    rows_before = [
        (row["part"], row["the_text_has"]) for row in worked_before["hours"]["part_by_part"]
    ]
    disk_now = [(row["kept"], row["the_text_has"]) for row in worked["disk"]["row_by_row"]]
    disk_before = [
        (row["kept"], row["the_text_has"]) for row in worked_before["disk"]["row_by_row"]
    ]
    if rows_now != rows_before or disk_now != disk_before:
        raise SystemExit("A row of the hours or of the disk moved.")
    folder_kb = int(
        subprocess.run(
            ["du", "-sk", str(STEP)], capture_output=True, text=True, check=True
        ).stdout.split()[0]
    )
    folder_bytes = sum(path.stat().st_size for path in STEP.rglob("*") if path.is_file())
    counted_at = time.strftime("%H:%M:%S UTC on %-d %B %Y", time.gmtime())
    hours_and_disk = {
        **said.AFTER_THE_FOURTH_RULINGS,
        "rows_of_10_1_that_moved": [],
        "rows_of_10_4_that_moved": [],
        "the_rows_of_10_1_as_the_text_has_them": [
            {"part": part, "hours": hours} for part, hours in rows_now
        ],
        "sum_of_the_rows_of_10_1": worked["hours"]["sum_of_the_rows_as_the_text_has_them"],
        "the_head_line_of_the_hours": {
            "with_priority": worked["hours"]["the_text_says"],
            "without_priority": worked["without_priority"]["the_whole_step"]["the_text_says"],
            "changed": False,
        },
        "sum_of_the_rows_of_10_4_megabytes": worked["disk"][
            "sum_of_the_rows_as_the_text_has_them"
        ],
        "the_folder_at_its_fullest": worked["disk"]["the_folder_at_its_fullest"],
        "the_one_sentence_of_10_4_that_moved": {
            "change": "disk-files-written-before-the-step",
            "old_words": by_label["disk-files-written-before-the-step"]["old"],
            "new_words": by_label["disk-files-written-before-the-step"]["new"],
            "the_step_s_folder_now": {
                "kilobytes_by_du": folder_kb,
                "megabytes_of_its_files": round(folder_bytes / 1e6, 2),
                "counted_at": counted_at,
                "when_the_two_readers_read": "2,320 kB by du in the record of the mend; 2.4 "
                "and 2.5 MB by the two readers' own counts",
                "note": "all of it was written before the step is built; the reader of ruling "
                "38 and the fixing of the text add to it",
            },
        },
        "the_free_disk": worked["disk"]["the_free_disk"]["read"],
    }

    page = record["page_for_the_owner"]
    if len(page.split()) > 250:
        raise SystemExit("The page for the owner has more than 250 words.")
    seeds = record["seeds_for_the_register"]
    seeds_before = json.loads(
        json.dumps(earlier["seeds_for_the_register"]).replace(SHA_BEFORE, new_digest)
    )

    settled = {
        "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "text": str(NEW),
        "sha256_of_the_text_i_started_from": SHA_BEFORE,
        "the_text_i_started_from_is_kept_as": str(BEFORE),
        "sha256_of_the_text": new_digest,
        "words": len(NEW.read_text().split()),
        "words_of_the_text_i_started_from": len(BEFORE.read_text().split()),
        "lines": NEW.read_text().count("\n"),
        "named_changes_before": NAMED_CHANGES_BEFORE,
        "named_changes_now": len(changes),
        "the_new_file_of_changes": str(HERE / THE_NEW_FILE),
        "kinds_of_the_new_changes": {
            kind: sum(1 for change in new if change["kind"] == kind)
            for kind in ("finding", "ruling", "followed through", "own reading")
        },
        "the_fourth_file_of_rulings": {
            "file": str(STEP / "RULINGS_OF_THE_COORDINATOR_1402.md"),
            "sha256": held["digests_held_against_their_files"]["rulings 34 to 38"],
            "where_the_text_holds_it": "the head (name and SHA-256), 0.1 (name), 0.4 (the "
            "first paragraph and rows 34 to 38), 2.5 (name and SHA-256), 9.1 (name)",
            "held_by": "hold.py, with the 33 digests that the text had before",
            "digests_in_the_text": held["digests_in_the_text"],
        },
        "findings": findings,
        "the_readers_words_held_against_the_text": {
            "the_two_readings": {str(path): sha256_of(path) for path in READINGS.values()},
            "how": "the words that each reader gives to put instead, without their line "
            "breaks, are looked for in the text, from which the brackets that name a ruling "
            "of the fourth file are taken out first",
            "finding_by_finding": the_readers_words(NEW.read_text()),
        },
        "changed_passages_that_name_their_ruling_in_brackets": with_a_ruling_named,
        "followed_through": followed,
        "rulings": rulings,
        "looked_at_and_left": said.LOOKED_AT_AND_LEFT,
        "hours_and_disk": hours_and_disk,
        "page_for_the_owner": page,
        "words_of_the_page_for_the_owner": len(page.split()),
        "the_page_for_the_owner_changed": page != earlier["page_for_the_owner"],
        "seeds_for_the_register": seeds,
        "the_seeds_for_the_register_changed": (
            "no entry changed; each names under `use` the "
            "SHA-256 of the text, which is now that of this text"
            if seeds == seeds_before
            else "CHANGED"
        ),
        "difference_against_the_text_i_started_from": str(difference),
        "the_difference": {
            "lines_of_the_text_i_started_from_that_changed_or_went": len(removed),
            "lines_that_are_new_or_changed": len(added),
            "hunks_with_three_lines_of_context": hunks,
            "every_changed_line_stands_in_a_named_change_of_the_new_file": True,
            "but_for_the_two_lines_that_the_clock_fills": by_the_clock_now,
            "sections_that_changed": changed_sections,
            "sections_untouched": untouched_sections,
            "the_three_fixed_sentences_of_8_2": "word for word as they were (the three rows "
            "of the table of 8.2, held by this script)",
        },
        "how_the_text_is_made": {
            "made_again": again.stdout.strip(),
            "read_from_the_clock_by_the_command_that_wrote_the_text": filled,
            "held_against_the_files_at": held["written_utc"],
            "nothing_of_the_step_is_built": held["nothing_of_the_step_is_built"],
            "the_record_of_the_mend_made_again_at": record["written_utc"],
            "the_103_named_changes_before_are_as_the_two_readers_read_them": True,
        },
        "scripts_changed": said.SCRIPTS_CHANGED,
        "questions_for_the_coordinator": said.QUESTIONS_AFTER_THE_FOURTH_RULINGS,
        "what_was_read_and_run": said.READ_AND_RUN_FOR_THE_SETTLING,
    }
    if settled["the_seeds_for_the_register_changed"] == "CHANGED":
        raise SystemExit("An entry of the register changed.")
    if settled["the_page_for_the_owner_changed"]:
        raise SystemExit("The page for the owner changed, and no number of it moved.")
    (HERE / "settled.json").write_text(
        json.dumps(settled, indent=1, ensure_ascii=False) + "\n"
    )
    print(
        json.dumps(
            {
                key: settled[key]
                for key in (
                    "written_utc",
                    "sha256_of_the_text",
                    "words",
                    "lines",
                    "named_changes_before",
                    "named_changes_now",
                    "kinds_of_the_new_changes",
                )
            }
        )
    )
    print(
        "the difference:",
        len(removed),
        "lines went or changed,",
        len(added),
        "are new or changed,",
        hunks,
        "hunks",
    )
    print("sections that changed:", changed_sections)
    print(
        "the step's folder now, kB by du:",
        folder_kb,
        "| MB of its files:",
        round(folder_bytes / 1e6, 2),
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
