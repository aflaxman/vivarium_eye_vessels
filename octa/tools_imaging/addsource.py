"""Append or replace (by key pmid/doi/url) one source record in imaging.sources.json.

Usage: addsource.py FILE JSON_OBJECT
"""
import json
import sys
from pathlib import Path

path = Path(sys.argv[1])
records = json.loads(path.read_text()) if path.exists() else []
new = json.loads(sys.argv[2])
new.setdefault("topic", "imaging")
for field in ("citation", "doi", "pmid", "url", "read_as", "topic", "what_it_says"):
    new.setdefault(field, "")


def key(record: dict) -> str:
    return record.get("pmid") or record.get("doi") or record.get("url") or record["citation"]


records = [r for r in records if key(r) != key(new)]
records.append(new)
path.write_text(json.dumps(records, indent=1, ensure_ascii=False) + "\n")
print(len(records), "sources")
