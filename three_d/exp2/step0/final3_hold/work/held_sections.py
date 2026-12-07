"""Compare the two texts section by section, and the numbers that stand in them. Read only."""

from __future__ import annotations

import collections
import difflib
import hashlib
import json
import re
import sys
from pathlib import Path

STEP = Path(__file__).resolve().parents[2]
FINAL2 = STEP / "final2"
KEPT = FINAL2 / "as_the_two_readers_read_it"


def sections_of(text: str) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {"the head of the text": []}
    name = "the head of the text"
    for line in text.split("\n"):
        if line.startswith(("## ", "### ")):
            name = line.lstrip("# ").strip()
            found[name] = []
        else:
            found[name].append(line)
    return found


NUMBER = re.compile(r"(?<![A-Za-z0-9_.])-?\d[\d,]*(?:\.\d+)?(?![A-Za-z0-9_])")


def main() -> int:
    before = (KEPT / "text_of_step_0.md").read_text()
    now = (FINAL2 / "text_of_step_0.md").read_text()
    a, b = sections_of(before), sections_of(now)
    print("the same heads in the same order:", list(a) == list(b), len(a))
    changed = [name for name in b if a[name] != b[name]]
    same = [name for name in b if a[name] == b[name]]
    print("changed:", len(changed), "| untouched:", len(same))
    for name in changed:
        print("  CHANGED:", name)
    for wanted in ("3.1", "3.2", "7.1", "7.2", "7.3", "8.1"):
        names = [name for name in b if name.startswith(wanted + " ")]
        assert len(names) == 1, (wanted, names)
        name = names[0]
        sha_a = hashlib.sha256("\n".join(a[name]).encode()).hexdigest()
        sha_b = hashlib.sha256("\n".join(b[name]).encode()).hexdigest()
        print(f"  {wanted}: {len(a[name])} lines before, {len(b[name])} now; the same line for line: {a[name] == b[name]}; {sha_a[:16]} / {sha_b[:16]}")
    # the whole of sections 3, 7 (but 7.4) and 8
    for wanted in ("3.", "3.3", "3.4", "3.5", "7.", "7.4", "8.", "8.2", "8.3", "6.1", "6.3", "6.4", "0.3", "1."):
        names = [name for name in b if name.startswith(wanted + " ")]
        for name in names:
            print(f"  {name[:60]!r}: the same: {a[name] == b[name]}")
            if a[name] != b[name]:
                for line in difflib.unified_diff(a[name], b[name], lineterm="", n=0):
                    if not line.startswith(("---", "+++")):
                        print("      ", line)
    # the fixed rows of 8.2
    name = [n for n in b if n.startswith("8.2 ")][0]
    rows_a = [line for line in a[name] if line.startswith("|")]
    rows_b = [line for line in b[name] if line.startswith("|")]
    print("the rows of the table of 8.2 the same:", rows_a == rows_b, len(rows_b))
    for row in rows_b:
        print("     ", row)
    # numbers: every number that stands in the two texts, counted
    count_a = collections.Counter(NUMBER.findall(before))
    count_b = collections.Counter(NUMBER.findall(now))
    gone = {k: count_a[k] - count_b[k] for k in count_a if count_a[k] > count_b[k]}
    came = {k: count_b[k] - count_a[k] for k in count_b if count_b[k] > count_a[k]}
    print("numbers that stand less often now:", json.dumps(gone, sort_keys=True))
    print("numbers that stand more often now:", json.dumps(came, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
