"""Append entries to the search log or the source list (JSON lists)."""
import json
import sys
from pathlib import Path

BASE = Path(
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/research"
)
FILES = {"search": BASE / "depth_flow.searches.json", "source": BASE / "depth_flow.sources.json"}


def main() -> None:
    kind = sys.argv[1]
    path = FILES[kind]
    entries = json.loads(path.read_text()) if path.exists() else []
    new = json.loads(sys.stdin.read())
    if isinstance(new, dict):
        new = [new]
    if kind == "source":
        keyed = {(e.get("pmid") or e.get("doi") or e.get("url") or e["citation"]): e for e in entries}
        for e in new:
            e.setdefault("topic", "depth_flow")
            keyed[(e.get("pmid") or e.get("doi") or e.get("url") or e["citation"])] = e
        entries = list(keyed.values())
    else:
        entries.extend(new)
    path.write_text(json.dumps(entries, indent=1, ensure_ascii=False) + "\n")
    print(f"{kind}: {len(entries)} entries")


if __name__ == "__main__":
    main()
