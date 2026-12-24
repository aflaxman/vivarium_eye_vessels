"""Edits of a file, each named by exact text, all or none:

    splice.py FILE EDITS

EDITS holds blocks, one after the other:

    <<<<<<<            the text that goes (it has to stand in the file exactly once)
    old text
    =======
    new text
    >>>>>>>

or, for a long stretch that goes, its first and its last line with a line of three dots between:

    <<<<<<<
    first line
    ...
    last line
    =======
    new text
    >>>>>>>
"""
import sys
from pathlib import Path

path, edits = Path(sys.argv[1]), Path(sys.argv[2])
text = path.read_text(encoding="utf-8")
blocks, state, old, new = [], None, [], []
for line in edits.read_text(encoding="utf-8").split("\n"):
    if line == "<<<<<<<":
        assert state is None, "a block begins in a block"
        state, old, new = "old", [], []
    elif line == "=======" and state == "old":
        state = "new"
    elif line == ">>>>>>>" and state == "new":
        blocks.append(("\n".join(old), "\n".join(new)))
        state = None
    elif state == "old":
        old.append(line)
    elif state == "new":
        new.append(line)
assert state is None and blocks, "an unfinished block, or none"
wrong = 0
for number, (old, new) in enumerate(blocks, 1):
    if "\n...\n" in old:
        first, last = old.split("\n...\n", 1)[0], old.rsplit("\n...\n", 1)[1]
        if text.count(first) != 1:
            print(f"block {number}: its beginning stands {text.count(first)} times: {first[:90]!r}")
            wrong += 1
            continue
        begin = text.index(first)
        end = text.find(last, begin + len(first))
        if end < 0:
            print(f"block {number}: its end was not found: {last[:90]!r}")
            wrong += 1
            continue
        old = text[begin : end + len(last)]
    if text.count(old) != 1:
        print(f"block {number}: stands {text.count(old)} times: {old[:120]!r}")
        wrong += 1
        continue
    text = text.replace(old, new)
if wrong:
    sys.exit(f"{wrong} of {len(blocks)} edits do not fit; nothing was written")
path.write_text(text, encoding="utf-8")
print(f"{path.name}: {len(blocks)} edits")
