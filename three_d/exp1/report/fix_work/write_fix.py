"""Writes report/fix.json (the result of the mend, in full) and report/fix.md (the same list, to read).

Both come from the entries beside this file.  The clock is read here, in the step that writes the time.
"""
import datetime
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = HERE.parent
sys.path.insert(0, str(HERE))
from entries_claims import CLAIMS  # noqa: E402
from entries_missing import MISSING, THIRD  # noqa: E402


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    readers = CLAIMS + MISSING
    changed = [e for e in readers if e["decision"] == "changed"]
    in_part = [e for e in readers if e["decision"] == "changed in part"]
    left = [e for e in readers if e["decision"] == "not changed"]
    if len(CLAIMS) != 14 or len(MISSING) != 39 or len(changed) + len(in_part) + len(left) != 53:
        raise SystemExit("the list does not hold the 14 and the 39 findings of the two readers")
    for entry in readers + THIRD:
        if entry["decision"].startswith("changed") and not entry.get("new"):
            raise SystemExit(f"{entry['id']} is changed and names no new sentence")
        if entry["decision"] == "not changed" and not entry.get("reason"):
            raise SystemExit(f"{entry['id']} is not changed and gives no reason")

    files = {
        "report": REPORT / "report.md",
        "page for the owner": REPORT / "summary_for_the_owner.md",
        "map of the obligations": REPORT / "met.md",
        "this list": REPORT / "fix.md",
        "this result": REPORT / "fix.json",
    }
    result = {
        "what": "Stage S of experiment 3D-1: the report mended from what its two readers found, from the "
        "coordinator's rulings (amendment A29) and from the third hand's result",
        "written": now,
        "result_file": str(REPORT / "fix.json"),
        "count": len(changed) + len(in_part),
        "count_is": "the findings of the two readers that led to a change of the report, of its page for the owner "
        "or of met.md (53 findings: 14 of the reader who attacked every claim, 39 of the reader who looked for what "
        "is left out); one of them is changed in part",
        "counts": {
            "findings of the two readers": 53,
            "changed": len(changed),
            "changed in part": [e["id"] for e in in_part],
            "not changed": [e["id"] for e in left],
            "the third hand's point (the task's own, counted apart)": THIRD[0]["decision"],
        },
        "in_three_sentences": (
            "Of the 53 findings of the two readers, 52 led to a change (one of them in part) and one did not, "
            "because amendment A29, point 8, rules it; where a finding met a ruling of A29 the ruling was taken, and "
            "the third hand's one place of another reading is told in section D.9 with both bounds (+0.02 and none) "
            "and whose reading each is. The word of every row is untouched (all 14 table lines that hold it are the "
            "same bytes as before), all 30 items of DISCLOSURES.md stand in section F (the build stops if one is "
            "missing), and all 220 quotes were held against their files when report.md was built. report.md and the "
            "page for the owner (250 words) were built from their sources by the two build scripts; the copies of "
            "before the fix are as the first mender left them."
        ),
        "files": [
            str(REPORT / "report.md"),
            str(REPORT / "summary_for_the_owner.md"),
            str(REPORT / "met.md"),
            str(REPORT / "fix.md"),
            str(REPORT / "fix.json"),
            str(REPORT / "build" / "parts"),
            str(REPORT / "build" / "owner" / "for_the_owner.md"),
            str(REPORT / "build" / "build_report.py"),
            str(REPORT / "build" / "quotes.json"),
            str(REPORT / "fix_work"),
            str(REPORT / "before_the_fix"),
        ],
        "sha256": {
            name: sha256(path) for name, path in files.items() if path.exists() and name not in ("this result", "this list")
        },
        "how_it_was_mended": [
            "The prose was changed in report/build/parts (all ten parts) and in report/build/owner/for_the_owner.md; "
            "report.md was made by report/build/build_report.py and summary_for_the_owner.md by "
            "report/build/build_owner_page.py. Neither built file was written by hand.",
            "report/build/build_report.py was changed in five places: four sentences of the cut annex are retold "
            "(each must stand exactly once); the table of seeds 1 and 2 has no column 'ratio less line'; the table of "
            "the families is cut out of addendum 1, E.2, whose digest the build holds; two values are read from "
            "frozen files (the gate's words on what its step 6b reads; the seconds of the 50 trainings from the "
            "queue's log); and the build stops unless every item of DISCLOSURES.md stands once in section F, the "
            "weights of the six twins of 8,000 steps stand in the freeze without scores, the generators of the runs "
            "of R are those the report names, and the 2D network has 118,356 weights.",
            "report/build/quotes.json has 220 quotes (175 before): 44 are new and one, of item 24 of the "
            "disclosures, is longer. Every one was found in its file by the build (white space collapsed).",
            "report/met.md was mended by a script of this step (report/fix_work/edit_met.py): ten places and three "
            "notes.",
            "The small scripts of this step are in report/fix_work: each changes a part only where the old sentence "
            "stands exactly once.",
        ],
        "rulings_of_A29_and_where_they_stand": {
            "1 how the reads of the test eyes are told": "the head; A; B; D.3, D.4, D.6, D.7, D.9; F; G; Annex 7.1 "
            "and 7.5; the page",
            "2 a signal volume is not earned": "A; H.3; the page",
            "3 stage R": "H.6 (the texts as they are, the two readings, the ruling as the coordinator's); A; the "
            "page",
            "4 'caught nine times in ten'": "C, 'How to read this section'; the six paragraphs 'How sharp the test "
            "was'; G, place 6",
            "5 the ratios of seeds 1 and 2": "D.1",
            "6 items 29 and 30 of the disclosures": "D.9 and F (item 29); THE GUARD, F and G (item 30)",
            "7 what a twin is": "THE GUARD, 'What a twin is'; A and the words; the page",
            "8 smaller points": "C, 'Keys of making 1 that the report does not print'; Annex 3.13 and limit 14 "
            "(the number in its table and no sentence); F, items 6 and 7; D.6 (A28, point 5)",
        },
        "findings": CLAIMS + MISSING + THIRD,
        "the_last_reading": [
            "The report was read once more from the top after it was built: the head, A, the words, THE GUARD, B, D, E, "
            "F, the head of G and H whole, with their tables; of C and of the 64 places of G the mended paragraphs. "
            "The few sentences that were polished after that reading were read again in the last build. The page "
            "for the owner was read last.",
            "No word of the rule changed: the 14 table lines of the report that hold the word of a row are the same "
            "bytes as before the fix, and every table line that changed is one of the 25 that this mend meant to "
            "change (the table of times of B, the table of seeds of D.1, one line of D.7, one cell of H.2, three "
            "lines of the annex).",
            "No number without a file: every number that this mend added is quoted from a fixed text by the build "
            "(which holds the quote against the text), read by the build from a frozen file (trained_out.json, "
            "the records, freeze.json, gate.json, queue.log), or said with its file beside it.",
            "No item of DISCLOSURES.md is missing: the build counted 30 items and found each once in section F.",
            "The words that the readers and the rulings took out were searched once more in both built files: what "
            "is left of them stands inside a quoted sentence of an older text, with what it means beside it.",
            "Every sentence that fix.md quotes as new was found in the built files by report/fix_work/check_fix.py "
            "(101 pieces).",
        ],
        "for_the_coordinator": [
            "Claims 14: A29, point 5, keeps the ratios of seeds 1 and 2 and does not speak of the column 'ratio less "
            "line (computed)'. I took the column out, as the reader asked, because it told on which side of the line "
            "a seed lies that the guard does not read. The ratios, the losses and the span 0.005 to 0.033 stay. If "
            "the coordinator wants the column back, it is two lines of build_report.py (seeds_table).",
            "Missing 6.3: the brief does not say in words how sharp a test was (for K2 the column has 0.26 to 0.57 "
            "beside margins of 0.02 and 0.05). The reader left that to the coordinator and A29 does not give the "
            "leave; point 4 turns such paragraphs into pointers. Not added.",
            "Section F is ordered by gravity, and this is the report's order: I put a new first group, 'The guard's "
            "line, and what was known of its words' (items 30 and 29), before the reads of the test eyes, because "
            "under this outcome every word rests on item 30. Item 28 stands with the reads of the test eyes.",
            "Limit 15 says 'the texts name no independent reader who read the line of 0.95 on 64 windows before it "
            "was fixed', not 'no independent reader attacked it': I read the protocol's section 11 and appendix A.9 "
            "and addendum 1, A.11, and searched both addenda for the line; I did not read their appendices line by "
            "line.",
            "The plain words under the table of the families (section B) are this report's own, written from the "
            "protocol's 2.4 to 2.6; the table itself is cut out of addendum 1, E.2, by the build.",
            "The times of the trainings (section B) are no number that a text asks for; they are counted from "
            "queue.log, whose digest in the freeze is that of its first 20,727 bytes: the 50 lines that end a training "
            "all lie within those bytes (the last of them begins before byte 7,300).",
            "D.9 says 'five of the 62 differences' differ in the flag 'decided' between the making and the third "
            "hand. That is a count of an outcome of a test, not which ones; the tables of C print m, b and the d_i "
            "of every difference anyway. If the coordinator reads it as an outcome that should not be told, it is "
            "one clause.",
            "report/write.json of the earlier step still holds the old text of the page under "
            "'summary_for_the_owner'; I did not change another step's result.",
            "Item 28 of the disclosures is told with 'other texts of the coordinator' where the item says 'the "
            "coordinator's order for the report', so that the report says nothing of how the work was ordered.",
        ],
        "not_done": [
            "report/tables/tables.md, numbers.json and the figure were not made again: no number of them changed. "
            "Four sentences of the annex are retold by the build, not in tables.md.",
            "The table of the stack as built (the fourth family) is not copied: addendum 1, E.2, holds the three "
            "formed families; the report quotes the protocol's sentence on the stack as built.",
            "No part of section C was rewritten beyond the places named in fix.md.",
        ],
        "not_checked": [
            "The tables that are cut from report/tables/tables.md and the annex were not held against the frozen "
            "files again; report/tables/checks.json and the first reader did that before this step.",
            "The prose of section C that this mend did not touch was not read again line by line; its 14 tables of "
            "differences are byte for byte those of before.",
            "The appendices of the two addenda, the protocol's sections 8 to 10 and 12.7 to 12.8, and amendments A12 "
            "to A25 of the coordinator were not read line by line.",
            "That nobody opened a score while the queue ran, and who had seen which word of the guard before 21:05 "
            "UTC, cannot be checked from files; the report tells both as the coordinator's account.",
            "The loss on the 64 fixed windows was not computed again; the losses are those of the records.",
            "Whether a browser or a viewer renders the long table cells of H.6 and of section B well was not looked "
            "at.",
        ],
        "refused_by_a_safeguard": "Nothing was refused. No tool and no safeguard stopped a step of this task. The "
        "two built files and fix.md were written by scripts from their sources, as the coordinator's note of 04:45 "
        "UTC asks for the built files; the tool that writes files was not asked for them.",
    }
    (REPORT / "fix.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")

    lines = [
        "# The report of stage S, mended: every finding, and what was done",
        "",
        f"Written at {now[11:16]} UTC on 6 December 2026 (the clock was read in the step that wrote this line). "
        "The same list stands in `report/fix.json`, in full.",
        "",
        "Two readers read the report: one attacked every claim (`report/attack_claims/for_the_writer.md`, 14 "
        "findings), one looked for what is left out (`report/attack_missing/for_the_writer.md`, 39 findings). A "
        "third hand computed the deciding numbers again (`report/third.json`). The coordinator ruled on what the "
        "readers asked (`COORDINATOR.md`, amendment A29, eight points) and added items 28, 29 and 30 to "
        "`DISCLOSURES.md`. Where a finding and a ruling meet, the ruling was taken.",
        "",
        f"**The count.** Of the 53 findings, {len(changed)} are changed, {len(in_part)} is changed in part and "
        f"{len(left)} is not changed. The third hand's point is changed and counted apart.",
        "",
        "**How it was mended.** The prose was changed in `report/build/parts` and in "
        "`report/build/owner/for_the_owner.md`; `report.md` and `summary_for_the_owner.md` were built from them by "
        "`report/build/build_report.py` and `report/build/build_owner_page.py`. Neither was written by hand. The "
        "copies of before stand in `report/before_the_fix/`.",
        "",
        "For each finding below: what the reader found, what was opened to check it, the decision, and the new "
        "sentence or the reason.",
    ]

    def section(title: str, entries: list) -> None:
        lines.extend(["", f"## {title}", ""])
        for entry in entries:
            lines.append(f"### {entry['id']}: {entry['decision']}")
            lines.append("")
            lines.append(f"- **The finding.** {entry['finding']}")
            lines.append(f"- **Opened.** {entry['opened']}")
            if entry.get("ruling"):
                lines.append(f"- **The ruling.** {entry['ruling']}")
            if entry.get("where"):
                lines.append(f"- **Where.** {entry['where']}")
            if entry["decision"].startswith("changed"):
                lines.append(f"- **New.** {entry['new']}")
            else:
                lines.append(f"- **The reason.** {entry['reason']}")
            lines.append("")

    section("The reader who attacked every claim (14 findings)", CLAIMS)
    section("The reader who looked for what is left out (39 findings)", MISSING)
    section("The third hand", THIRD)

    lines.extend(["## The rulings of amendment A29, and where they stand in the report", ""])
    for point, where in result["rulings_of_A29_and_where_they_stand"].items():
        lines.append(f"- Point {point}: {where}.")
    lines.extend(["", "## The last reading", ""])
    lines.extend(f"- {line}" for line in result["the_last_reading"])
    lines.extend(["", "## For the coordinator", ""])
    lines.extend(f"{n}. {line}" for n, line in enumerate(result["for_the_coordinator"], 1))
    lines.extend(["", "## Not done", ""])
    lines.extend(f"- {line}" for line in result["not_done"])
    lines.extend(["", "## Not checked", ""])
    lines.extend(f"- {line}" for line in result["not_checked"])
    lines.extend(["", "## Refused by a safeguard", "", result["refused_by_a_safeguard"], ""])
    (REPORT / "fix.md").write_text("\n".join(lines))
    print("fix.json and fix.md written at", now, "; changed", len(changed), "; in part", len(in_part), "; not changed", len(left))


main()
