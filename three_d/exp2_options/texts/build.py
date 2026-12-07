"""Write what_follows.md, quotes_checked.json and ../texts.json from the template, the quotes and the frozen records.

Every quoted passage is searched in its file first; if one is not found, or the template asks
for a passage that the list does not hold, nothing is written. The tables of numbers are read
from the frozen records of the queue and from the gate's file, key by key. Reads text and JSON
only; opens no file of a test eye and no file of answers.
"""
import datetime
import hashlib
import json
import os
import re
import sys

import check_quotes
import quotes
import summary

HERE = os.path.dirname(os.path.abspath(__file__))
EXP1 = f"{quotes.BASE}/exp1"
RUNS = f"{EXP1}/harness/runs"
TEMPLATE = os.path.join(HERE, "what_follows.template.md")
OUT_TEXT = os.path.join(HERE, "what_follows.md")
OUT_QUOTES = os.path.join(HERE, "quotes_checked.json")
OUT_RESULT = os.path.join(os.path.dirname(HERE), "texts.json")

ARMS = ("R", "H", "N", "Z", "X", "R0", "2D-V", "2D-P")


def read_json(path: str) -> dict:
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def sha256_of(path: str) -> str:
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def table_of_trained_out(record: dict) -> tuple[str, list[dict]]:
    """The guard's numbers, arm by arm, as a table and as rows for the result file."""
    lines = [
        "| arm | loss at 2,000 | loss at 4,000 | ratio | word at 2,000 | loss at 8,000 | ratio | word at 4,000 |",
        "|---|---|---|---|---|---|---|---|",
    ]
    rows = []
    for arm in ARMS:
        first = record["at_2000"][arm]
        second = record.get("at_4000", {}).get(arm)
        row = {
            "arm": arm,
            "loss_at_2000": first["loss_at_2000"],
            "loss_at_4000": first["loss_at_4000"],
            "ratio_2000_to_4000": first["ratio"],
            "word_at_2000": first["word"],
            "loss_at_8000": second["loss_at_8000"] if second else None,
            "ratio_4000_to_8000": second["ratio"] if second else None,
            "word_at_4000": second["word"] if second else None,
        }
        rows.append(row)
        if second:
            tail = f"{second['loss_at_8000']:.4f} | {second['ratio']:.4f} | {second['word']}"
        else:
            tail = "no twin of 8,000 steps | - | not asked"
        lines.append(
            f"| {arm} | {first['loss_at_2000']:.4f} | {first['loss_at_4000']:.4f} | {first['ratio']:.4f} "
            f"| {first['word']} | {tail} |"
        )
    return "\n".join(lines), rows


def table_of_rows(making: dict) -> tuple[str, list[dict]]:
    """The word of every row with the guard's words of its arms. No difference and no score."""
    lines = [
        "| row | word | read at steps | its arms: word at 2,000 / word at 4,000 | seeds 3 and 4 called |",
        "|---|---|---|---|---|",
    ]
    rows = []
    for name, row in making.items():
        arms = []
        for arm, words in row["trained_out"].items():
            late = words["at_4000"] if words["at_4000"] is not None else "no entry"
            arms.append(f"{arm}: {words['at_2000']} / {late}")
        rows.append(
            {
                "row": name,
                "word": row["word"],
                "read_at_steps": row["read_at_steps"],
                "trained_out": row["trained_out"],
                "seeds_3_and_4": row["seeds_3_and_4"],
                "sentences": row["sentences"],
                "two_readings": row["two_readings"],
                "cut": row["cut"],
            }
        )
        called = "yes" if row["seeds_3_and_4"]["called"] else "no"
        lines.append(f"| {name} | {row['word']} | {row['read_at_steps']:,} | {'; '.join(arms)} | {called} |")
    return "\n".join(lines), rows


def table_of_sentences(making: dict) -> str:
    lines = ["| row | the sentence names that the row carries |", "|---|---|"]
    for name, row in making.items():
        lines.append(f"| {name} | {', '.join('`' + one + '`' for one in row['sentences'])} |")
    return "\n".join(lines)


def table_of_gate(step: dict) -> tuple[str, dict]:
    means = step["mean_class_voxels"]
    excess = step["mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1"]
    tubes = step["tubes_of_every_tube_field_printed_for_S4"]["fields"]
    counts = [one["tubes"] for one in tubes.values()]
    shares = [one["share_of_tubes_at_30_um"] for one in tubes.values()]
    lengths = [one["mean_length_um"] for one in tubes.values()]
    numbers = {
        "mean_class_voxels": means,
        "excess_of_the_tube_fields": excess,
        "within_10_percent_of_the_training_eyes": step["within_10_percent_of_the_training_eyes"],
        "the_word_anatomy_may_be_used_for_R_against_N": step["the_word_anatomy_may_be_used_for_R_against_N"],
        "fields_are": step["fields_are"],
        "tubes_a_field_least_and_most": [min(counts), max(counts)],
        "share_of_tubes_at_30_um_least_and_most": [min(shares), max(shares)],
        "mean_length_um_least_and_most": [min(lengths), max(lengths)],
    }
    lines = [
        "| key of step 7 | value |",
        "|---|---|",
        f"| `mean_class_voxels.training_eyes_6001_to_6005` | {means['training_eyes_6001_to_6005']:,} |",
        f"| `mean_class_voxels.tube_fields_7001_to_7005` | {means['tube_fields_7001_to_7005']:,} |",
        f"| `mean_class_voxels.tube_fields_7001_to_7006` | {means['tube_fields_7001_to_7006']:,} |",
        f"| `mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1.7001_to_7005` | {excess['7001_to_7005']} |",
        f"| `mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1.7001_to_7006` | {excess['7001_to_7006']} |",
        f"| `within_10_percent_of_the_training_eyes` | {json.dumps(step['within_10_percent_of_the_training_eyes'])} |",
        f"| `the_word_anatomy_may_be_used_for_R_against_N` | {json.dumps(step['the_word_anatomy_may_be_used_for_R_against_N'])} |",
        f"| `fields_are` | {step['fields_are']} |",
        f"| `tubes_of_every_tube_field_printed_for_S4.fields.*.tubes`, least and most of the six fields | {min(counts):,} and {max(counts):,} |",
        f"| `...share_of_tubes_at_30_um`, least and most | {min(shares)} and {max(shares)} |",
        f"| `...mean_length_um`, least and most | {min(lengths)} and {max(lengths)} |",
    ]
    return "\n".join(lines), numbers


def runs_by_steps() -> dict:
    """Count the run folders by their names alone: arm, seed and steps."""
    counted: dict[str, list[str]] = {"2000": [], "4000": [], "8000": []}
    for name in sorted(os.listdir(RUNS)):
        match = re.fullmatch(r"(R0|R|H|N|Z|X|2D-V|2D-P)_s(\d)(?:_(4000|8000))?", name)
        if match and os.path.isdir(os.path.join(RUNS, name)):
            counted[match.group(3) or "2000"].append(name)
    return counted


def moves_of_the_ratio(rows: list[dict]) -> str:
    lines = ["| arm | ratio, 2,000 to 4,000 | ratio, 4,000 to 8,000 | the second less the first | distance of the nearer one from 0.95 |", "|---|---|---|---|---|"]
    for row in rows:
        if row["ratio_4000_to_8000"] is None:
            continue
        first, second = row["ratio_2000_to_4000"], row["ratio_4000_to_8000"]
        nearer = min(abs(first - 0.95), abs(second - 0.95))
        lines.append(f"| {row['arm']} | {first:.4f} | {second:.4f} | {second - first:+.4f} | {nearer:.4f} |")
    return "\n".join(lines)


def main() -> int:
    if check_quotes.main() != 0:
        print("nothing written: a passage was not found")
        return 1
    by_identity = {identity: (key, section, passage) for identity, key, section, passage in quotes.QUOTES}
    with open(TEMPLATE, encoding="utf-8") as handle:
        template = handle.read()

    trained_out = read_json(f"{RUNS}/trained_out.json")
    making = read_json(f"{RUNS}/makings/making_1.json")
    gate = read_json(f"{EXP1}/gate/gate.json")
    step7 = gate["steps"]["7 tube fields beside the training eyes"]
    step8 = gate["steps"]["8 C1 to C5 on eye 6006"]
    step8b = gate["steps"]["8b C1 to C4 on the first random and held scan with r = 0"]

    guard_table, guard_rows = table_of_trained_out(trained_out)
    rows_table, rows = table_of_rows(making)
    gate_table, gate_numbers = table_of_gate(step7)
    counted = runs_by_steps()
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M")

    tables = {
        "trained_out": guard_table,
        "rows": rows_table,
        "sentences": table_of_sentences(making),
        "gate7": gate_table,
        "moves": moves_of_the_ratio(guard_rows),
    }
    values = {
        "now": now,
        "passages": str(len(quotes.QUOTES)),
        "line": str(trained_out["line"]),
        "trained_out_written": trained_out["written"],
        "runs_2000": str(len(counted["2000"])),
        "runs_4000": str(len(counted["4000"])),
        "runs_8000": str(len(counted["8000"])),
        "runs_all": str(sum(len(one) for one in counted.values())),
        "three": summary.IN_THREE_SENTENCES,
        "five": "\n".join(f"{number}. {one}" for number, one in enumerate(summary.FIVE_THINGS, start=1)),
        "coordinator": "\n".join(f"{number}. {one}" for number, one in enumerate(summary.FOR_THE_COORDINATOR, start=1)),
        "not_known": "\n".join(f"{number}. {one}" for number, one in enumerate(summary.NOT_KNOWN, start=1)),
        "refused": summary.REFUSED_BY_A_SAFEGUARD,
        "sources": "\n".join(
            f"| {name} | `three_d{path[len(quotes.BASE):]}` |"
            for name, path in (quotes.SOURCES[key] for key in quotes.SOURCES)
        ),
    }

    used: set[str] = set()
    unknown: list[str] = []

    def render(match: re.Match) -> str:
        kind, name = match.group(1), match.group(2)
        if kind in ("q", "is", "i", "s"):
            if name not in by_identity:
                unknown.append(f"{kind}:{name}")
                return match.group(0)
            used.add(name)
            key, section, passage = by_identity[name]
            where = f"({quotes.SOURCES[key][0]}, {section})"
            words = "«" + passage + "»"
            if kind == "q":
                return f"> {words} {where}"
            if kind == "is":
                return f"{words} {where}"
            if kind == "i":
                return words
            return where
        if kind == "table":
            if name not in tables:
                unknown.append(f"{kind}:{name}")
                return match.group(0)
            return tables[name]
        if kind == "v":
            if name not in values:
                unknown.append(f"{kind}:{name}")
                return match.group(0)
            return values[name]
        unknown.append(f"{kind}:{name}")
        return match.group(0)

    text = re.sub(r"\[\[(q|is|i|s|table|v):(?!spans\]\])([A-Za-z0-9_]+)\]\]", render, template)

    # Every stretch between the two marks of a quotation, as it stands in the text that is
    # written, is searched once more: it has to stand in one of the files, word for word.
    plain_sources = {}
    for key, (_, path) in quotes.SOURCES.items():
        with open(path, encoding="utf-8") as handle:
            plain_sources[key] = check_quotes.plain(handle.read())
    spans = re.findall("«(.*?)»", text, flags=re.DOTALL)
    not_in_a_file = [one for one in spans if not any(check_quotes.plain(one) in body for body in plain_sources.values())]
    if not_in_a_file:
        print("nothing written:", len(not_in_a_file), "quoted stretches stand in no file:")
        for one in not_in_a_file:
            print("   ", check_quotes.plain(one)[:200])
        return 1
    if text.count("«") != text.count("»") or text.count("«") != len(spans):
        print("nothing written: the marks of a quotation do not pair")
        return 1
    # The short forms set words of a text in single quotes: each has to stand in a file, and
    # each has to stand in a short form.
    short_forms = " ".join(
        [summary.IN_THREE_SENTENCES]
        + summary.FIVE_THINGS
        + summary.FOR_THE_COORDINATOR
        + summary.NOT_KNOWN
        + summary.SILENT
        + [one["answer"] for one in summary.THE_POINTS.values()]
    )
    wrong = [
        one
        for one in summary.QUOTED
        if not any(check_quotes.plain(one) in body for body in plain_sources.values()) or one not in short_forms
    ]
    if wrong:
        print("nothing written: words that the short forms quote stand in no file, or in no short form:", wrong)
        return 1
    text = text.replace("[[v:spans]]", str(len(spans)))
    if unknown or "[[" in text:
        print("nothing written: the template asks for what is not there:", unknown or "an open bracket")
        return 1

    checked = []
    for identity, key, section, passage in quotes.QUOTES:
        checked.append(
            {
                "id": identity,
                "file": quotes.SOURCES[key][1],
                "text": quotes.SOURCES[key][0],
                "section": section,
                "words": passage,
                "found_in_its_file": True,
                "used_in_what_follows": identity in used,
            }
        )
    with open(OUT_TEXT, "w", encoding="utf-8") as handle:
        handle.write(text)
    with open(OUT_QUOTES, "w", encoding="utf-8") as handle:
        json.dump(
            {
                "what": "every passage that what_follows.md quotes, searched in its file when the text was written",
                "written_utc": now,
                "how_found": "the words in the same order, with line breaks and the '>' marks of a quoted block taken as spaces",
                "passages": checked,
            },
            handle,
            indent=1,
            ensure_ascii=False,
        )

    files = [
        OUT_RESULT,
        OUT_TEXT,
        OUT_QUOTES,
        os.path.join(HERE, "what_follows.template.md"),
        os.path.join(HERE, "quotes.py"),
        os.path.join(HERE, "summary.py"),
        os.path.join(HERE, "check_quotes.py"),
        os.path.join(HERE, "build.py"),
    ]
    result = {
        "what": "what the fixed texts of experiment 3D-1 say follows from the word 'not decided: not trained out'",
        "written_utc": now,
        "result_file": OUT_RESULT,
        "the_text": OUT_TEXT,
        "in_three_sentences": summary.IN_THREE_SENTENCES,
        "the_five_things_a_designer_must_know": summary.FIVE_THINGS,
        "the_points": summary.THE_POINTS,
        "where_the_texts_are_silent": summary.SILENT,
        "for_the_coordinator": summary.FOR_THE_COORDINATOR,
        "not_known": summary.NOT_KNOWN,
        "refused_by_a_safeguard": summary.REFUSED_BY_A_SAFEGUARD,
        "from_the_frozen_records": {
            "the_guard": {
                "file": f"{RUNS}/trained_out.json",
                "line": trained_out["line"],
                "written": trained_out["written"],
                "arms": guard_rows,
            },
            "the_rows": {"file": f"{RUNS}/makings/making_1.json", "rows": rows},
            "the_gate_on_the_tube_fields": {
                "file": f"{EXP1}/gate/gate.json",
                "key": "steps -> '7 tube fields beside the training eyes'",
                "numbers": gate_numbers,
            },
            "the_gate_on_the_checks": {
                "file": f"{EXP1}/gate/gate.json",
                "key": "steps -> '8 C1 to C5 on eye 6006' and '8b C1 to C4 on the first random and held scan with r = 0'",
                "fixed_random_held_pass_C1_to_C4": step8["fixed_random_held_pass_C1_to_C4"],
                "as_built_fails_in_every_scan": step8["as_built_fails_in_every_scan"],
                "C5_passes": step8["C5"]["passes"],
                "step_8b_passes": step8b["passes"],
                "the_gate_passes": gate["passes"],
            },
            "the_runs_by_their_folder_names": {
                "folder": RUNS,
                "at_2000_steps": counted["2000"],
                "at_4000_steps": counted["4000"],
                "at_8000_steps": counted["8000"],
            },
        },
        "the_fixed_texts": {
            name: {"file": path, "sha256": sha256_of(path)}
            for name, path in (
                ("protocol, version 2", quotes.SOURCES["P"][1]),
                ("addendum 1", quotes.SOURCES["A1"][1]),
                ("addendum 2", quotes.SOURCES["A2"][1]),
                ("the coordinator's amendments", quotes.SOURCES["C"][1]),
            )
        },
        "quotes": checked,
        "files": files,
        "the_text_in_full": text,
    }
    with open(OUT_RESULT, "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=1, ensure_ascii=False)
    not_used = [one["id"] for one in checked if not one["used_in_what_follows"]]
    print("written:", OUT_TEXT, len(text.splitlines()), "lines")
    print("written:", OUT_QUOTES)
    print("written:", OUT_RESULT)
    print("passages in the list and not used in the text:", not_used)
    return 0


if __name__ == "__main__":
    sys.exit(main())
