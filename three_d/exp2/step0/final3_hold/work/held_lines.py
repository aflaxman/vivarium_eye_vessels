"""Every changed line of the difference, with the named change that it stands in. Read only;
prints, and writes the list as JSON to the file that is named as its one argument."""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

STEP = Path(__file__).resolve().parents[2]
FINAL2 = STEP / "final2"
HOLD = STEP / "final3_hold"


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    apply = load(FINAL2 / "apply.py", "apply_of_final2")
    new = apply.changes_of(FINAL2 / "changes_6_the_two_readers.txt")
    for number, change in enumerate(new, 104):
        change["number"] = number
    lines = (HOLD / "difference_mine.txt").read_text().split("\n")
    out = []
    hunk = 0
    old_no = new_no = 0
    lonely = []
    for line in lines[2:]:
        if line.startswith("@@"):
            hunk += 1
            found = re.match(r"@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@", line)
            old_no, new_no = int(found.group(1)), int(found.group(2))
            continue
        if line.startswith("-"):
            body, side, where = line[1:], "old", old_no
            old_no += 1
        elif line.startswith("+"):
            body, side, where = line[1:], "new", new_no
            new_no += 1
        else:
            old_no += 1
            new_no += 1
            continue
        owners = []
        for change in new:
            words = change[side]
            if body in words.split("\n") or words in body:
                owners.append(change)
        entry = {
            "hunk": hunk,
            "side": "went" if side == "old" else "came",
            "line": where,
            "words": body if len(body) <= 160 else body[:150] + " ...",
            "changes": [f"{c['number']} {c['label']}" for c in owners],
            "kinds": sorted({c["kind"] for c in owners}),
            "for": sorted({c["for"] for c in owners}),
        }
        if not owners:
            lonely.append(entry)
        out.append(entry)
    print("hunks:", hunk, "| lines that went:", sum(e["side"] == "went" for e in out), "| lines that came:", sum(e["side"] == "came" for e in out))
    print("lines in no named change:", len(lonely))
    for entry in lonely:
        print("   ", entry["side"], entry["line"], "|", entry["words"])
    used = {name for e in out for name in e["changes"]}
    print("named changes of file 6 that own a changed line:", len(used), "of", len(new))
    missing = [f"{c['number']} {c['label']}" for c in new if f"{c['number']} {c['label']}" not in used]
    print("named changes that own none:", missing)
    # a line owned by more than one change
    for entry in out:
        if len(entry["changes"]) > 1:
            print("   owned by", entry["changes"], "|", entry["side"], entry["line"])
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
