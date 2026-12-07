"""Writes report/obligations.md and report/obligations.json from the three parts.

Run from this folder with /opt/vev/bin/python -B build.py. It reads files and writes the two files
of the list; it changes nothing else. Every quote is searched in its file after white space is
collapsed and the marks of bold type and of quoted blocks are taken away.
"""

import datetime
import hashlib
import json
import re
import sys
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List, Optional

from part_1 import PART_1
from part_2 import PART_2
from notes import NOTES
from part_3 import PART_3

HERE = Path(__file__).resolve().parent
EXP = HERE.parent.parent
OUT_MD = HERE.parent / "obligations.md"
OUT_JSON = HERE.parent / "obligations.json"

FILES: Dict[str, str] = {
    "P": "protocol/protocol.md",
    "A1": "protocol/addendum_1.md",
    "A2": "protocol/addendum_2.md",
    "CO": "COORDINATOR.md",
    "FM": "reading/records/FORMAT.md",
    "SI": "reading/SILENCES.md",
    "RM": "reading/README.md",
    "FX": "reading/fixed.json",
    "DI": "DISCLOSURES.md",
}
NAMES: Dict[str, str] = {
    "P": "the protocol, version 2",
    "A1": "addendum 1",
    "A2": "addendum 2",
    "CO": "the coordinator's amendments",
    "FM": "the format of the reading",
    "SI": "the list of silences for the report",
    "RM": "the README of the reading",
    "FX": "how the reading was fixed",
    "DI": "the disclosures",
    "TASK": "the order for this report",
}
OTHER_FILES: List[str] = [
    "harness/runs/trained_out.json",
    "harness/runs/makings/making_1.json",
    "harness/runs/makings/making_2.json",
    "harness/runs/scores.json",
    "harness/runs/scores_second.json",
    "harness/runs/freeze.json",
    "harness/runs/test_eyes_begun.json",
    "harness/runs/queue_start.json",
    "harness/runs/scorers_on_the_threshold_fields.json",
    "harness/runs/rules_against_the_scorers.json",
    "harness/runs/rules/rules.json",
    "harness/reading.sha256",
    "gate/gate.json",
    "gate/report.md",
    "report_printed_0248.txt",
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def collapsed(text: str) -> str:
    text = text.replace("**", "")
    text = re.sub(r"(?m)^\s*>\s?", "", text)
    return re.sub(r"\s+", " ", text).strip()


def strings_of(thing: Any) -> List[str]:
    if isinstance(thing, str):
        return [thing]
    if isinstance(thing, dict):
        return [s for value in thing.values() for s in strings_of(value)]
    if isinstance(thing, list):
        return [s for value in thing for s in strings_of(value)]
    return []


def text_of(key: str) -> str:
    path = EXP / FILES[key]
    raw = path.read_text(encoding="utf-8")
    if path.suffix == ".json":
        raw = "\n".join(strings_of(json.loads(raw)))
    return collapsed(raw)


def read_json(relative: str) -> Any:
    return json.loads((EXP / relative).read_text(encoding="utf-8"))


def thousands(number: float) -> str:
    return f"{int(number):,}"


def from_the_line(ratio: float, line: float) -> str:
    distance = Decimal(repr(ratio)) - Decimal(repr(line))
    side = "above" if distance >= 0 else "below"
    return f"{abs(distance):.4f} {side} the line"


def trained_out_lines(trained: Dict[str, Any]) -> List[Dict[str, Any]]:
    line = trained["line"]
    rows: List[Dict[str, Any]] = []
    for part, first, second in (("at_2000", 2000, 4000), ("at_4000", 4000, 8000)):
        for arm, entry in trained[part].items():
            ratio = entry["ratio"]
            rows.append(
                {
                    "arm": arm,
                    "steps": first,
                    "loss": entry[f"loss_at_{first}"],
                    "loss_at_twice_the_steps": entry[f"loss_at_{second}"],
                    "ratio": ratio,
                    "line": line,
                    "ratio_less_the_line": str(Decimal(repr(ratio)) - Decimal(repr(line))),
                    "from_the_line": from_the_line(ratio, line),
                    "word": entry["word"],
                    "key": f"{part} -> {arm}",
                }
            )
    return rows


def filled(placeholders: Dict[str, str], text: Optional[str]) -> Optional[str]:
    if text is None:
        return None
    for name, value in placeholders.items():
        text = text.replace(name, value)
    return text


def main() -> int:
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    sources = {key: text_of(key) for key in FILES}
    digests = {FILES[key]: sha256(EXP / FILES[key]) for key in FILES}
    digests.update({name: sha256(EXP / name) for name in OTHER_FILES})

    trained = read_json("harness/runs/trained_out.json")
    making = read_json("harness/runs/makings/making_1.json")
    gate = read_json("gate/gate.json")
    freeze = read_json("harness/runs/freeze.json")
    on_thresholds = read_json("harness/runs/scorers_on_the_threshold_fields.json")
    step_7 = gate["steps"]["7 tube fields beside the training eyes"]
    printed = gate["steps"]["9 printed for the report"]["by_the_maker"]
    checks = printed["C1_to_C4_of_the_training_scans_printed_and_not_asked"]

    table = trained_out_lines(trained)
    trained_text = (
        "From trained_out.json (written "
        + trained["written"]
        + "; the distance from the line is the ratio less 0.95, worked here from the file's two numbers): "
        + " ".join(
            f"{row['arm']} at {thousands(row['steps'])} steps: loss {row['loss']!r} after "
            f"{thousands(row['steps'])} steps and {row['loss_at_twice_the_steps']!r} after "
            f"{thousands(2 * row['steps'])}; ratio {row['ratio']!r}; {row['from_the_line']}; "
            f"'{row['word']}'."
            for row in table
        )
        + " No entry at 4,000 steps for R0 and 2D-P: they were not trained again."
    )
    tubes = step_7["tubes_of_every_tube_field_printed_for_S4"]["fields"]
    tubes_text = "By the gate: " + "; ".join(
        f"tube field {field}: {thousands(entry['tubes'])} tubes, {entry['share_of_tubes_at_30_um']} of them at "
        f"30 um (mean length {entry['mean_length_um']} um)"
        for field, entry in tubes.items()
    ) + "."
    extra = making["S4-K"]["extra"]
    assert extra["runs"] == making["S5"]["extra"]["runs"]
    assert extra["largest_run_share"] == making["S5"]["extra"]["largest_run_share"]
    runs_text = (
        "Making 1 gives, for the run of R's seed 0 that the rows read (mean over the twelve main test "
        f"volumes): {extra['runs']['artery']:g} artery runs and {extra['runs']['vein']:g} vein runs; the "
        f"largest artery run holds {extra['largest_run_share']['artery']!r} of the artery voxels of K and the "
        f"largest vein run {extra['largest_run_share']['vein']!r} of the vein voxels."
    )
    room = checks["least_room_of_each_bound"]
    outside = checks["scans_outside_a_bound"]
    room_text = (
        f"By the gate, over {checks['scans']} scans: "
        + "; ".join(
            f"{name} {entry['room']} (field {entry['scan'][0]}, {entry['scan'][1]}, scan {entry['scan'][2]}"
            + (f"; {entry['scans_read']} scans read" if entry["scans_read"] != checks["scans"] else "")
            + ")"
            for name, entry in room.items()
        )
        + ". Outside a bound: "
        + "; ".join(
            f"field {entry['scan'][0]}, {entry['scan'][1]}, scan {entry['scan'][2]} (instrument seed "
            f"{entry['instrument_seed']}), part {', '.join(entry['parts'])}"
            for entry in outside
        )
        + ". That scan trains arm N."
    )
    means = step_7["mean_class_voxels"]
    over = step_7["mean_class_voxels_of_the_tube_fields_over_the_eyes_less_1"]
    within = step_7["within_10_percent_of_the_training_eyes"]
    anatomy_text = (
        f"By the gate: mean class voxels of the training eyes 6001 to 6005: {means['training_eyes_6001_to_6005']}; "
        f"of the tube fields 7001 to 7005: {means['tube_fields_7001_to_7005']} ({over['7001_to_7005']} more, "
        f"written 10.6 %; within 10 %: {within['7001_to_7005']}); of 7001 to 7006: "
        f"{means['tube_fields_7001_to_7006']} ({over['7001_to_7006']} more, written 10.8 %; within 10 %: "
        f"{within['7001_to_7006']}). fields_are: '{step_7['fields_are']}'. "
        f"the_word_anatomy_may_be_used_for_R_against_N: {step_7['the_word_anatomy_may_be_used_for_R_against_N']}."
    )
    two = freeze["two_scorers"]
    early = on_thresholds["two_scorers"]
    scorers_text = (
        f"On the threshold fields, before the test eyes were read (written {on_thresholds['written']}): "
        f"{thousands(early['numbers_compared'])} numbers compared, largest difference "
        f"{early['largest_difference']!r}, disagreements {early['disagreements']}, agree: "
        f"{on_thresholds['agree']}. At the freeze (written {freeze['written']}): "
        f"{thousands(two['numbers_compared'])} numbers compared, largest difference "
        f"{two['largest_difference']!r}, disagreements {two['disagreements']}, agree: {two['agree']}; the "
        f"second scorer made what the scan could show itself: "
        f"{two['second_scorer_made_what_the_scan_could_show_itself']}."
    )
    freeze_text = (
        f"freeze.json: SHA-256 {digests['harness/runs/freeze.json']} (taken by this step at {now}; the "
        f"freeze's own log names the same digest), written {freeze['written']}, {thousands(len(freeze['files']))} "
        f"files named, queue_ended: {freeze['queue_ended']}."
    )
    placeholders = {
        "@TRAINED_OUT_TABLE@": trained_text,
        "@TUBES@": tubes_text,
        "@RUNS@": runs_text,
        "@ROOM@": room_text,
        "@ANATOMY@": anatomy_text,
        "@SCORERS@": scorers_text,
        "@FREEZE@": freeze_text,
    }

    obligations: List[Dict[str, Any]] = []
    missing: List[str] = []
    for number, entry in enumerate(PART_1 + PART_2 + PART_3, start=1):
        part, title, kind, quotes, asks, in_this_run, where = entry
        found_sources = []
        for key, section, words in quotes:
            if key == "TASK":
                found: Optional[bool] = None
                file_name = "(no file: the order for this report)"
            else:
                found = collapsed(words) in sources[key]
                file_name = FILES[key]
                if not found:
                    missing.append(f"{number} [{key}] {words[:90]}")
            found_sources.append(
                {
                    "file": file_name,
                    "what": NAMES[key],
                    "section": section,
                    "words": words,
                    "found_in_the_file": found,
                }
            )
        obligations.append(
            {
                "number": number,
                "part": part,
                "title": title,
                "kind": kind,
                "sources": found_sources,
                "asks": filled(placeholders, asks),
                "in_this_run": filled(placeholders, in_this_run),
                "where_the_numbers_stand": where,
            }
        )
    if missing:
        print("QUOTES THAT WERE NOT FOUND:")
        for line in missing:
            print("  ", line)
        return 1

    rows = {
        name: {
            "word": row["word"],
            "word_on_three_seeds": row["word_on_three_seeds"],
            "word_on_five_seeds": row["word_on_five_seeds"],
            "two_readings": row["two_readings"],
            "sentences": row["sentences"],
            "cut": row["cut"],
            "read_at_steps": row["read_at_steps"],
            "trained_out": row["trained_out"],
            "seeds_3_and_4": row["seeds_3_and_4"],
        }
        for name, row in making.items()
    }
    notes = NOTES
    kinds: Dict[str, int] = {}
    for item in obligations:
        kinds[item["kind"]] = kinds.get(item["kind"], 0) + 1
    parts: Dict[str, List[int]] = {}
    for item in obligations:
        parts.setdefault(item["part"], []).append(item["number"])

    result = {
        "what": "what the report of stage S of experiment 3D-1 must hold: the numbered list of obligations",
        "written_utc": now,
        "result_file": str(OUT_JSON),
        "list_file": str(OUT_MD),
        "count": len(obligations),
        "by_kind": kinds,
        "parts": {part: {"first": numbers[0], "last": numbers[-1]} for part, numbers in parts.items()},
        "how_a_quote_was_held": (
            "Every quote was searched in its file by this step's script, after white space was collapsed and "
            "the marks of bold type (**) and of quoted blocks (>) were taken away; quotes of reading/fixed.json "
            "were searched in its texts. Quotes from the order for this report stand in no file and could not "
            "be searched."
        ),
        "the_state_that_the_list_is_written_for": {
            "the_words_of_making_1": rows,
            "trained_out": {"file": "harness/runs/trained_out.json", "line": trained["line"], "rows": table},
            "the_gate_on_the_tube_fields": {
                "fields_are": step_7["fields_are"],
                "more_class_voxels_than_the_eyes": over,
                "the_word_anatomy_may_be_used_for_R_against_N": step_7[
                    "the_word_anatomy_may_be_used_for_R_against_N"
                ],
            },
        },
        "sha256_of_the_files_read": digests,
        "obligations": obligations,
        "for_the_coordinator": notes["for_the_coordinator"],
        "not_done": notes["not_done"],
        "not_checked": notes["not_checked"],
        "refused_by_a_safeguard": notes["refused_by_a_safeguard"],
    }
    OUT_JSON.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    lines: List[str] = []
    lines.append("# What the report of stage S of experiment 3D-1 must hold")
    lines.append("")
    lines.append(
        f"A numbered list of {len(obligations)} obligations, written {now} (UTC; the clock was read in the "
        "step that wrote this file). It is no report and tells no result beyond the word that the fixed "
        "reading gave. Each obligation names the file and the section that ask for it, quotes their words "
        "exactly, and says in one plain line what they ask of the report. Where a number of this run "
        "belongs to an obligation, it stands under 'In this run' with the file and the key."
    )
    lines.append("")
    lines.append("**The state that the list is written for.** Making 1 gives every one of the seven rows the word")
    lines.append("`not decided: not trained out`. The guard 'trained out' gave it: arm R, which every row reads,")
    lines.append("was not trained out at 2,000 steps and not at 4,000 steps, and arm H not at 4,000. So the report")
    lines.append("has no pass and no fail to tell. Its centre is part B.")
    lines.append("")
    lines.append("**Kinds.** *states*: the report says it. *prints*: the report gives the numbers, in a table.")
    lines.append("*beside a word*: a sentence that the word of a row carries. *must not*: what the report does")
    lines.append("not say or do.")
    lines.append("")
    lines.append("**How a quote was held.** " + result["how_a_quote_was_held"])
    lines.append("")
    lines.append("**Files, with the names used below.**")
    lines.append("")
    lines.append("| name below | file under `three_d/exp1` | SHA-256 when read |")
    lines.append("|---|---|---|")
    for key, relative in FILES.items():
        lines.append(f"| {NAMES[key]} | `{relative}` | `{digests[relative]}` |")
    lines.append(f"| {NAMES['TASK']} | no file: the task text of this report | - |")
    lines.append("")
    lines.append("**Parts.**")
    lines.append("")
    for part, numbers in parts.items():
        lines.append(f"- {part}: {numbers[0]} to {numbers[-1]}")
    lines.append("")
    current = ""
    for item in obligations:
        if item["part"] != current:
            current = item["part"]
            lines.append(f"## {current}")
            lines.append("")
        lines.append(f"### {item['number']}. {item['title']}")
        lines.append("")
        lines.append(f"- Kind: {item['kind']}")
        for source in item["sources"]:
            where = f"`{source['file']}`" if source["found_in_the_file"] is not None else source["file"]
            lines.append(f"- From {where}, {source['section']}: \"{source['words']}\"")
        lines.append(f"- Asks: {item['asks']}")
        if item["in_this_run"]:
            lines.append(f"- In this run: {item['in_this_run']}")
        if item["where_the_numbers_stand"]:
            lines.append(f"- File and key: {item['where_the_numbers_stand']}")
        lines.append("")
    lines.append("## For the coordinator")
    lines.append("")
    for index, note in enumerate(notes["for_the_coordinator"], start=1):
        lines.append(f"{index}. {note}")
    lines.append("")
    lines.append("## Not done")
    lines.append("")
    for note in notes["not_done"]:
        lines.append(f"- {note}")
    lines.append("")
    lines.append("## Not checked")
    lines.append("")
    for note in notes["not_checked"]:
        lines.append(f"- {note}")
    lines.append("")
    lines.append("## Refused by a safeguard")
    lines.append("")
    lines.append(notes["refused_by_a_safeguard"])
    lines.append("")
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"written {now}: {len(obligations)} obligations; kinds {kinds}")
    for part, numbers in parts.items():
        print(f"  {part}: {numbers[0]} to {numbers[-1]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
