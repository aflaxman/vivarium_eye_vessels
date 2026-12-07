"""Builds by_code.json from the part files of this folder and checks every source.

Each part file is a JSON list of entries. A source with line > 0 must hold its words on
that line of its file (white space folded); a source with line 0 must be a path that exists.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "by_code.json"
MAX_BYTES = 30_000_000


def fold(text: str) -> str:
    return " ".join(text.split())


def line_of(path: Path, number: int) -> str | None:
    if not path.is_file() or path.stat().st_size > MAX_BYTES:
        return None
    with path.open(encoding="utf-8", errors="replace") as lines:
        for count, line in enumerate(lines, start=1):
            if count == number:
                return line
    return None


def check(entries: list[dict]) -> list[str]:
    wrong = []
    for index, entry in enumerate(entries):
        for key in ("numbers", "from", "to", "kind", "done", "use", "sources", "note"):
            if key not in entry:
                wrong.append(f"entry {index} ({entry.get('numbers')}): no {key}")
        if not isinstance(entry.get("from"), int) or not isinstance(entry.get("to"), int):
            wrong.append(f"entry {index} ({entry.get('numbers')}): from/to are no whole numbers")
        elif entry["from"] > entry["to"]:
            wrong.append(f"entry {index} ({entry.get('numbers')}): from > to")
        if not entry.get("sources"):
            wrong.append(f"entry {index} ({entry.get('numbers')}): no source")
        for source in entry.get("sources", []):
            path = Path(source["path"])
            if source["line"] == 0:
                if not path.exists():
                    wrong.append(f"entry {index} ({entry['numbers']}): no such path {path}")
                continue
            line = line_of(path, source["line"])
            if line is None:
                wrong.append(f"entry {index} ({entry['numbers']}): cannot read {path}:{source['line']}")
            elif fold(source["words"]) not in fold(line):
                wrong.append(
                    f"entry {index} ({entry['numbers']}): {path}:{source['line']} does not hold "
                    f"{source['words']!r}; it holds {fold(line)[:200]!r}"
                )
    return wrong


def main() -> int:
    entries: list[dict] = []
    extra: dict[str, list] = {
        "heard_of_not_found": [],
        "not_seeds_but_look_like_them": [],
        "what_i_searched": [],
        "what_i_did_not_search": [],
        "could_not_determine": [],
    }
    for part in sorted(HERE.glob("part_*.json")):
        held = json.loads(part.read_text())
        if isinstance(held, list):
            entries.extend(held)
        else:
            entries.extend(held.get("entries", []))
            for key in extra:
                extra[key].extend(held.get(key, []))
    wrong = check(entries)
    for key in extra:
        for index, item in enumerate(extra[key]):
            if isinstance(item, dict) and item.get("sources"):
                probe = {"numbers": f"{key}[{index}] {item.get('numbers')}", "from": 0, "to": 0, "kind": "", "done": "", "use": "", "note": "", "sources": item["sources"]}
                wrong += check([probe])
    for line in wrong:
        print("WRONG", line)
    written = subprocess.run(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], capture_output=True, text=True).stdout.strip()
    result = {"written_utc": written, "entries": entries, **extra}
    if "--write" in sys.argv:
        OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n")
        print("wrote", OUT, "at", written)
    print(len(entries), "entries,", sum(len(e["sources"]) for e in entries), "sources,", len(wrong), "wrong")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
