"""Hold the named changes of the sixth file against the two texts. Read only; prints."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

STEP = Path(__file__).resolve().parents[2]
FINAL2 = STEP / "final2"
KEPT = FINAL2 / "as_the_two_readers_read_it"


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    apply = load(FINAL2 / "apply.py", "apply_of_final2")
    before = (KEPT / "text_of_step_0.md").read_text()
    now = (FINAL2 / "text_of_step_0.md").read_text()
    print("before", hashlib.sha256(before.encode()).hexdigest())
    print("now   ", hashlib.sha256(now.encode()).hexdigest())

    # the five files of before: are their changes those that the two readers read?
    earlier = []
    for path in sorted(FINAL2.glob("changes_*.txt")):
        if path.name == "changes_6_the_two_readers.txt":
            continue
        earlier += apply.changes_of(path)
    kept_changes = json.loads((KEPT / "changes.json").read_text())
    stripped = [{k: v for k, v in c.items() if k != "number"} for c in kept_changes]
    print("changes of files 1 to 5:", len(earlier), "; as the kept record has them:", earlier == stripped)
    all_now = json.loads((FINAL2 / "changes.json").read_text())
    print("changes.json now:", len(all_now), "; its first 103 are the kept ones:", all_now[:103] == kept_changes)

    new = apply.changes_of(FINAL2 / "changes_6_the_two_readers.txt")
    print("changes of file 6:", len(new))
    kinds: dict[str, int] = {}
    for change in new:
        kinds[change["kind"]] = kinds.get(change["kind"], 0) + 1
    print("kinds:", kinds)
    print("file 6 as changes.json has it:", new == [{k: v for k, v in c.items() if k != "number"} for c in all_now[103:]])

    # apply the 45 to the text before; the clock lines are set as filled_in.json has them
    filled_now = json.loads((FINAL2 / "filled_in.json").read_text())
    filled_before = json.loads((KEPT / "filled_in.json").read_text())
    text = before
    for change in new:
        count = text.count(change["old"])
        if count != 1:
            print("NOT ONCE:", change["label"], count)
            return 1
        text = text.replace(change["old"], change["new"])
    clock = [
        ("Written " + filled_before["WRITTEN"], "Written " + filled_now["WRITTEN"]),
        (
            filled_before["FREE_GB"] + " GB (of 10^9 bytes, the unit of the floor) were free at " + filled_before["FREE_TIME"],
            filled_now["FREE_GB"] + " GB (of 10^9 bytes, the unit of the floor) were free at " + filled_now["FREE_TIME"],
        ),
    ]
    for old, fresh in clock:
        print("clock line stands once before:", text.count(old) == 1)
        text = text.replace(old, fresh)
    print("the text before + the 45 changes + the two clock lines == the text now:", text == now)
    for change in new:
        if now.count(change["new"]) != 1:
            print("new words not once in the text now:", change["label"], now.count(change["new"]))
    # every label unique, no change empty
    labels = [c["label"] for c in new]
    print("labels unique:", len(set(labels)) == len(labels))
    for number, change in enumerate(new, 104):
        print(f"{number:4d} | {change['kind']:16s} | {change['for']:38s} | {change['place']} | {change['label']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
