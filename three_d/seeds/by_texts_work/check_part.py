"""Check the entries of one part file against the files that they cite.

Usage: python -I -B check_part.py PART.json [PART.json ...]

Every source of every entry has a path, a line number and words. The words have to
stand on that line of that file (white space is read as one blank). Prints what fails.
Changes nothing.
"""

import json
import sys
from pathlib import Path

KINDS = {"eye", "scan", "tube field", "training", "draw", "other"}
CLOSED = (
    "/scratchpad/octa/round3/",
    "/scratchpad/octa/eval/",
    "/scratchpad/octa/data/",
    "/scratchpad/three_d/exp1_kept/",
    "/scratchpad/three_d/depth_forms/",
    "/three_d/exp1/harness/cache/",
    "/three_d/exp1/harness/cache_few/",
    "/three_d/exp1/harness/runs_trial/",
    "/three_d/exp1/harness/kept_for_the_record/",
    "/answers_own/",
    "/test_answers_own/",
    "rules_trial.log",
)


def squeeze(text: str) -> str:
    return " ".join(text.split())


def lines_of(path: str, cache: dict[str, list[str]]) -> list[str]:
    if path not in cache:
        cache[path] = Path(path).read_text(encoding="utf-8", errors="replace").split("\n")
    return cache[path]


def check(part: Path, cache: dict[str, list[str]]) -> tuple[int, int, list[str]]:
    entries = json.loads(part.read_text(encoding="utf-8"))
    faults: list[str] = []
    sources = 0
    for number, entry in enumerate(entries):
        where = f"{part.name}[{number}] {entry.get('numbers')!r}"
        for key in ("numbers", "from", "to", "kind", "done", "use", "sources", "note"):
            if key not in entry:
                faults.append(f"{where}: no '{key}'")
        if not isinstance(entry.get("from"), int) or not isinstance(entry.get("to"), int):
            faults.append(f"{where}: from and to are not whole numbers")
        elif entry["from"] > entry["to"]:
            faults.append(f"{where}: from above to")
        if entry.get("kind") not in KINDS:
            faults.append(f"{where}: kind {entry.get('kind')!r}")
        if not entry.get("sources"):
            faults.append(f"{where}: no source")
        for source in entry.get("sources", []):
            sources += 1
            path, line, words = source["path"], source["line"], source["words"]
            if any(part_of in path for part_of in CLOSED):
                faults.append(f"{where}: source in a closed place: {path}")
                continue
            try:
                lines = lines_of(path, cache)
            except OSError as error:
                faults.append(f"{where}: cannot read {path}: {error}")
                continue
            if not 1 <= line <= len(lines):
                faults.append(f"{where}: {path} has no line {line}")
                continue
            if squeeze(words) not in squeeze(lines[line - 1]):
                near = [
                    n + 1
                    for n in range(max(0, line - 4), min(len(lines), line + 3))
                    if squeeze(words) in squeeze(lines[n])
                ]
                faults.append(
                    f"{where}: words not on {path}:{line}: {words[:70]!r}"
                    + (f" (they stand on line {near})" if near else "")
                )
    return len(entries), sources, faults


def main() -> None:
    cache: dict[str, list[str]] = {}
    total_entries = total_sources = 0
    all_faults: list[str] = []
    for name in sys.argv[1:]:
        entries, sources, faults = check(Path(name), cache)
        total_entries += entries
        total_sources += sources
        all_faults += faults
        print(f"{name}: {entries} entries, {sources} sources, {len(faults)} faults")
    for fault in all_faults:
        print("  FAULT", fault)
    print(f"all: {total_entries} entries, {total_sources} sources, {len(all_faults)} faults")


if __name__ == "__main__":
    main()
