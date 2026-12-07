"""Search every quote of the two reads in the file it is said to come from.

A quote is looked for three ways, in this order, and the first that finds it is named:
  exact       the words as given, white space run together
  unmarked    the same with the marks of the page taken away on both sides
              (bold stars, the "> " of a quoted block, back ticks)
  not found   neither
Nothing is changed in any file that is read.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

EXP1 = Path(__file__).resolve().parents[3]
READ = Path(__file__).resolve().parents[1]

FILES = {
    "protocol": EXP1 / "protocol" / "protocol.md",
    "addendum 1": EXP1 / "protocol" / "addendum_1.md",
    "addendum 2": EXP1 / "protocol" / "addendum_2.md",
    "coordinator": EXP1 / "COORDINATOR.md",
    "departures": EXP1 / "harness" / "DEPARTURES.md",
    "harness departures": EXP1 / "harness" / "DEPARTURES.md",
    "readme": EXP1 / "harness" / "README.md",
    "format": EXP1 / "reading" / "records" / "FORMAT.md",
    "silences": EXP1 / "reading" / "records" / "SILENCES.md",
    "run_queue.py": EXP1 / "harness" / "run_queue.py",
    "places.py": EXP1 / "harness" / "places.py",
}


def run_together(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def unmarked(text: str) -> str:
    text = re.sub(r"(?m)^\s*>\s?", "", text)
    text = text.replace("**", "").replace("`", "")
    return run_together(text)


def file_of(name: str) -> Path | None:
    key = name.strip().lower()
    for known, path in FILES.items():
        if key == known or key.startswith(known):
            return path
    return None


def look(words: str, path: Path, cache: dict[Path, tuple[str, str]]) -> str:
    if path not in cache:
        raw = path.read_text(encoding="utf-8")
        cache[path] = (run_together(raw), unmarked(raw))
    exact, bare = cache[path]
    if run_together(words) in exact:
        return "exact"
    if unmarked(words) in bare:
        return "unmarked"
    return "not found"


def quotes_of(node: object, where: str, out: list[tuple[str, str, str, str]]) -> None:
    if isinstance(node, dict):
        if {"file", "words"} <= set(node) and isinstance(node["words"], str):
            out.append(
                (where, str(node["file"]), str(node.get("section", "")), node["words"])
            )
            return
        for key, value in node.items():
            quotes_of(value, f"{where}/{key}", out)
    elif isinstance(node, list):
        if (
            len(node) == 3
            and all(isinstance(part, str) for part in node)
            and file_of(node[0])
        ):
            out.append((where, node[0], node[1], node[2]))
            return
        for index, value in enumerate(node):
            label = index
            if isinstance(value, dict) and "number" in value:
                label = f"#{value['number']}"
            quotes_of(value, f"{where}[{label}]", out)


def main() -> int:
    cache: dict[Path, tuple[str, str]] = {}
    result: dict[str, object] = {"checked": 0, "exact": 0, "unmarked": 0, "not_found": []}
    rows: list[dict[str, str]] = []
    for name in ("letter.json", "silences.json"):
        found: list[tuple[str, str, str, str]] = []
        quotes_of(json.loads((READ / name).read_text(encoding="utf-8")), name, found)
        for where, file_name, section, words in found:
            path = file_of(file_name)
            how = "no such file" if path is None else look(words, path, cache)
            rows.append(
                {
                    "where": where,
                    "file": file_name,
                    "section": section,
                    "how": how,
                    "words": words,
                }
            )
    result["checked"] = len(rows)
    result["exact"] = sum(row["how"] == "exact" for row in rows)
    result["unmarked"] = sum(row["how"] == "unmarked" for row in rows)
    result["not_found"] = [row for row in rows if row["how"] not in ("exact", "unmarked")]
    result["found_only_without_marks"] = [
        {"where": row["where"], "file": row["file"], "section": row["section"]}
        for row in rows
        if row["how"] == "unmarked"
    ]
    result["rows"] = [
        {k: row[k] for k in ("where", "file", "section", "how")} for row in rows
    ]
    (Path(__file__).parent / "quotes_checked.json").write_text(
        json.dumps(result, indent=1), encoding="utf-8"
    )
    print(result["checked"], result["exact"], result["unmarked"], len(result["not_found"]))
    for row in result["not_found"]:
        print("NOT FOUND:", row["where"], "|", row["file"], "|", row["section"])
        print("   ", row["words"][:300])
    return 0


if __name__ == "__main__":
    sys.exit(main())
