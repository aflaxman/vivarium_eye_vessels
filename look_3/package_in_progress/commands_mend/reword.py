"""reword.py EDITS.py [--write]: changes words in documents whatever their line breaks. EDITS.py holds a list EDITS of (file, old words, new words); the old words
stand once in the file as its paragraphs read with single blanks. The paragraph, list item or table row is wrapped again as wide as the file has its lines."""

import re
import runpy
import sys
import textwrap
from pathlib import Path

TREE = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
WIDTH = {"docs/model.md": 98, "docs/validation.md": 98, "README.rst": 98, "CHANGELOG.rst": 76}
BULLET = re.compile(r"(\s*)(- |\* |\d+\. )")


def is_text(line):
    return bool(line.strip()) and not line.lstrip().startswith("|") and not line.startswith(("#", "```", ".. "))


def blocks_of(lines):
    n = 0
    while n < len(lines):
        if lines[n].lstrip().startswith("|"):
            yield n, n + 1, None, None
            n += 1
            continue
        if not is_text(lines[n]):
            n += 1
            continue
        begin = n
        found = BULLET.match(lines[n])
        lead = found.group(0) if found else re.match(r"\s*", lines[n]).group(0)
        rest = " " * len(lead)
        n += 1
        while n < len(lines) and is_text(lines[n]) and lines[n].startswith(rest) and not lines[n][len(rest):].startswith(" ") and not BULLET.match(lines[n]):
            n += 1
        yield begin, n, lead, rest


edits = runpy.run_path(sys.argv[1])["EDITS"]
write = "--write" in sys.argv
held, wrong = {}, 0
for name, old, new in edits:
    if name not in held:
        held[name] = (TREE / name).read_text(encoding="utf-8").split("\n")
    lines = held[name]
    # a new list item or paragraph inside the new words begins with a line break and "- ", or with an empty line
    new = new.replace("\n\n", " \x01 ").replace("\n- ", " \x02 ")
    old, new = " ".join(old.split()), " ".join(new.split())
    hits = []
    for begin, end, lead, rest in blocks_of(lines):
        text = lines[begin] if lead is None else " ".join(line.strip() for line in lines[begin:end])
        if old in text:
            hits.append((begin, end, lead, rest, text, text.count(old)))
    if len(hits) != 1 or hits[0][5] != 1:
        wrong += 1
        print(f"NOT ONCE ({sum(h[5] for h in hits)}) in {name}: {old[:110]}")
        continue
    begin, end, lead, rest, text, _ = hits[0]
    text = text.replace(old, new)
    if lead is None:
        lines[begin] = text
        continue
    mark = lead.strip()
    body = text[len(mark):].strip() if mark else text.strip()
    laid = []
    for part in re.split(r"(?=[\x01\x02])", body):
        if part[:1] == "\x01":
            laid.append("")
        part = part.strip("\x01\x02 ")
        if part:
            laid += textwrap.wrap(part, WIDTH[name], initial_indent=lead, subsequent_indent=rest, break_long_words=False, break_on_hyphens=False)
    lines[begin:end] = laid
print(f"{len(edits) - wrong} of {len(edits)} edits fit")
if write and not wrong:
    for name, lines in held.items():
        (TREE / name).write_text("\n".join(lines), encoding="utf-8")
    print("written")
