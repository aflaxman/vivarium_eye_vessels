"""Apply the answers to the readers to a copy of the draft. Every edit must find its place
exactly once; the draft itself is not touched."""

from __future__ import annotations

import importlib
import re
import sys
from pathlib import Path

here = Path(__file__).parent
sys.path.insert(0, str(here))
draft, out = Path(sys.argv[1]), Path(sys.argv[2])
text = draft.read_text()
failed: list[str] = []


def swap(old: str, new: str) -> None:
    global text
    if text.count(old) != 1:
        failed.append(f"swap, found {text.count(old)} times: {old[:70]!r}")
        return
    text = text.replace(old, new)


def between(start: str, end: str, new: str) -> None:
    global text
    if text.count(start) != 1 or text.count(end) < 1:
        failed.append(f"between, start {text.count(start)}, end {text.count(end)}: {start[:60]!r}")
        return
    first = text.index(start)
    last = text.index(end, first + len(start))
    text = text[:first] + new + text[last:]


for name in sys.argv[3:]:
    module = importlib.import_module(name)
    module.edits(swap, between)
text = re.sub(r"^(## \d+\. .*?) \(Q\d+\)$", r"\1", text, flags=re.M)
out.write_text(text)
print(f"{len(failed)} edits failed")
for line in failed:
    print("  ", line)
