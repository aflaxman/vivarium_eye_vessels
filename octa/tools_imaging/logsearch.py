"""Append one search record to imaging.searches.json: tool, query, results, opened."""
import json
import sys
from pathlib import Path

path = Path(sys.argv[1])
records = json.loads(path.read_text()) if path.exists() else []
records.append(
    {"tool": sys.argv[2], "query": sys.argv[3], "results": int(sys.argv[4]), "opened": sys.argv[5]}
)
path.write_text(json.dumps(records, indent=1, ensure_ascii=False) + "\n")
print(len(records), "searches logged")
