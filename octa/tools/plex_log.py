"""Append entries to the search log or the source list of the plexus research.

usage: plex_log.py search TOOL QUERY RESULTS OPENED
       plex_log.py source JSON_OBJECT
       plex_log.py count
"""
import json
import sys
from pathlib import Path

BASE = Path(
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b"
    "/scratchpad/octa/research"
)
SEARCHES = BASE / "plexuses.searches.json"
SOURCES = BASE / "plexuses.sources.json"


def load(path: Path) -> list:
    if path.exists():
        return json.loads(path.read_text())
    return []


def save(path: Path, data: list) -> None:
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")


def main() -> None:
    kind = sys.argv[1]
    if kind == "search":
        tool, query, results, opened = sys.argv[2:6]
        data = load(SEARCHES)
        data.append({"tool": tool, "query": query, "results": int(results), "opened": opened})
        save(SEARCHES, data)
        print(len(data), "searches")
    elif kind == "source":
        entry = json.loads(sys.argv[2])
        entry.setdefault("topic", "plexuses")
        data = load(SOURCES)
        keys = [(d.get("pmid") or d.get("doi") or d.get("url") or d["citation"]) for d in data]
        key = entry.get("pmid") or entry.get("doi") or entry.get("url") or entry["citation"]
        if key in keys:
            data[keys.index(key)] = entry
        else:
            data.append(entry)
        save(SOURCES, data)
        print(len(data), "sources")
    elif kind == "count":
        print(len(load(SEARCHES)), "searches;", len(load(SOURCES)), "sources")


if __name__ == "__main__":
    main()
