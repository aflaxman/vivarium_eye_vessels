"""exact.py EDITS.py: exact replacements in files of the tree, all of them or none. EDITS.py holds a list EDITS of (file, old text, new text); every old text stands once in its file
as the edits before it leave it."""

import runpy
import sys
from pathlib import Path

TREE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
held, wrong = {}, 0
for number, (name, old, new) in enumerate(runpy.run_path(sys.argv[1])["EDITS"]):
    text = held.setdefault(name, (TREE / name).read_text(encoding="utf-8"))
    count = text.count(old)
    if count != 1:
        wrong += 1
        print(f"edit {number} stands {count} times in {name}: {old[:120]!r}")
        continue
    held[name] = text.replace(old, new)
if wrong:
    sys.exit("nothing is written")
for name, text in held.items():
    (TREE / name).write_text(text, encoding="utf-8")
print(f"written: {', '.join(held)}")
