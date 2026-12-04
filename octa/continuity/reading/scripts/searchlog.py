"""List every literature search of this task from the session transcript: tool, query and number of hits.

Usage: python -I searchlog.py TRANSCRIPT.jsonl
Prints one JSON line per search in the order in which they were made.
"""
import json
import re
import sys
from pathlib import Path


def main() -> None:
    calls: dict[str, dict] = {}
    order: list[str] = []
    for raw in Path(sys.argv[1]).read_text(errors="replace").splitlines():
        try:
            event = json.loads(raw)
        except json.JSONDecodeError:
            continue
        content = event.get("message", {}).get("content")
        if not isinstance(content, list):
            continue
        for part in content:
            if not isinstance(part, dict):
                continue
            if part.get("type") == "tool_use" and part.get("name", "").endswith("search_articles"):
                calls[part["id"]] = {"tool": "PubMed", "query": part.get("input", {}).get("query", "")}
                order.append(part["id"])
            elif part.get("type") == "tool_result" and part.get("tool_use_id") in calls:
                text = json.dumps(part.get("content"))
                found = re.search(r'total_count\\*"?:\s*(\d+)', text)
                calls[part["tool_use_id"]]["hits"] = int(found.group(1)) if found else None
    for number, call_id in enumerate(order, start=1):
        print(json.dumps({"order": number, **calls[call_id]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
