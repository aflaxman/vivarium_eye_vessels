"""Append one search record to _logs/searches.jsonl.

usage: logsearch.py LOGFILE TOOL QUERY RESULTS OPENED
"""
import json
import sys


def main() -> None:
    logfile, tool, query, results, opened = sys.argv[1:6]
    with open(logfile, "a", encoding="utf-8") as handle:
        handle.write(
            json.dumps(
                {"tool": tool, "query": query, "results": int(results), "opened": opened},
                ensure_ascii=False,
            )
            + "\n"
        )


if __name__ == "__main__":
    main()
