"""The readers' general words of a tile test, one reader after the other."""
import json
import sys
from pathlib import Path

for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
    entry = json.loads(line)
    if entry.get("type") != "result":
        continue
    result = entry.get("result") or {}
    if isinstance(result, str):
        result = json.loads(result)
    print("=" * 100)
    for key, value in result.items():
        if key == "squares":
            print("calls:", "".join("R" if s["call"] == "real" else "s" for s in value))
        else:
            print(f"--- {key}\n{value}")
