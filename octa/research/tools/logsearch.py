"""Append entries to the search log. Usage: logsearch.py TOOL QUERY RESULTS OPENED [more quadruples]."""
import json
import sys
from pathlib import Path

LOG = Path(__file__).resolve().parent.parent / "prior_work.searches.json"


def main() -> None:
    entries = json.loads(LOG.read_text()) if LOG.exists() else []
    args = sys.argv[1:]
    if len(args) % 4:
        raise SystemExit("arguments must come in groups of four")
    for i in range(0, len(args), 4):
        tool, query, results, opened = args[i : i + 4]
        entries.append({"tool": tool, "query": query, "results": int(results), "opened": opened})
    LOG.write_text(json.dumps(entries, indent=1, ensure_ascii=False))
    print(len(entries), "entries")


if __name__ == "__main__":
    main()
