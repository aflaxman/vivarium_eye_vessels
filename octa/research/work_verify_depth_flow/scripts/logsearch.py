"""Append one search-log entry to my working log (JSON lines). Usage: logsearch.py TOOL QUERY RESULTS OPENED"""
import json
import sys
from pathlib import Path

LOG = Path(__file__).resolve().parent.parent / "my_searches.jsonl"
tool, query, results, opened = sys.argv[1:5]
with LOG.open("a") as fh:
    fh.write(json.dumps({"tool": tool, "query": query, "results": int(results), "opened": opened}, ensure_ascii=False) + "\n")
print(sum(1 for _ in LOG.open()), "entries")
