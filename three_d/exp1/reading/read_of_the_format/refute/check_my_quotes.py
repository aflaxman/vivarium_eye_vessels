"""Search every sentence that for_the_coordinator.md gives between « and » in the file
named after it. White space is run together on both sides; nothing else is changed."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

EXP1 = Path(__file__).resolve().parents[3]
PAGE = Path(__file__).resolve().parents[1] / "for_the_coordinator.md"

FILES = {
    "protocol": EXP1 / "protocol" / "protocol.md",
    "addendum 1": EXP1 / "protocol" / "addendum_1.md",
    "addendum 2": EXP1 / "protocol" / "addendum_2.md",
    "coordinator": EXP1 / "COORDINATOR.md",
    "departures": EXP1 / "harness" / "DEPARTURES.md",
    "format": EXP1 / "reading" / "records" / "FORMAT.md",
    "silences": EXP1 / "reading" / "records" / "SILENCES.md",
    "answers": EXP1 / "reading" / "records" / "answers" / "S4K_depth_calls_seeds.json",
}


def run_together(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def main() -> int:
    page = PAGE.read_text(encoding="utf-8")
    found = re.findall(r"«(.+?)»\s*\[([^,\]]+),([^\]]*)\]", page, flags=re.S)
    opened, closed = page.count("«"), page.count("»")
    rows = []
    for words, name, section in found:
        raw = FILES[name.strip().lower()].read_text(encoding="utf-8")
        as_it_stands = run_together(raw)
        # A passage that the file sets off has "> " before each of its lines.
        without_the_mark = run_together(re.sub(r"(?m)^\s*>\s?", "", raw))
        wanted = run_together(words)
        rows.append(
            {
                "file": name.strip(),
                "section": section.strip(),
                "in_the_file": wanted in as_it_stands or wanted in without_the_mark,
                "in_a_passage_set_off": wanted not in as_it_stands
                and wanted in without_the_mark,
                "words": wanted,
            }
        )
    out = {
        "quotes": len(rows),
        "marks_opened": opened,
        "marks_closed": closed,
        "not_in_the_file": [row for row in rows if not row["in_the_file"]],
        "rows": rows,
    }
    Path(__file__).with_name("my_quotes_checked.json").write_text(json.dumps(out, indent=1))
    print(len(rows), opened, closed, len(out["not_in_the_file"]))
    for row in out["not_in_the_file"]:
        print("NOT FOUND:", row["file"], row["section"], "|", row["words"][:200])
    return 0


if __name__ == "__main__":
    sys.exit(main())
