"""Append one source record to notes/sources.jsonl (the working list from which sources.json is built).

Usage: python -I addsrc.py NOTES_DIR  (the record is read as JSON from standard input)
A record with a key that is already present replaces the earlier one.
"""
import json
import sys
from pathlib import Path


def main() -> None:
    path = Path(sys.argv[1]) / "sources.jsonl"
    record = json.loads(sys.stdin.read())
    for field in ("key", "citation", "read", "summary"):
        if not record.get(field):
            raise SystemExit(f"missing field: {field}")
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()] if path.exists() else []
    rows = [row for row in rows if row["key"] != record["key"]] + [record]
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))
    print(f"{len(rows)} sources; added or replaced {record['key']}")


if __name__ == "__main__":
    main()
