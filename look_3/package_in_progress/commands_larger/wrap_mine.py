"""wrap_mine.py FILE WIDTH [--write]: the paragraphs of a document of the work tree that this work changed (against /dev/shm/larger_f/found) and that have a
line which is too long or ends too early, broken anew at WIDTH. No word is changed; tables, code and headings stay as they are."""
import difflib
import re
import sys
import textwrap
from pathlib import Path

ROOT = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/wt/whole")
name, width, write = sys.argv[1], int(sys.argv[2]), "--write" in sys.argv
path = ROOT / name
lines = path.read_text(encoding="utf-8").split("\n")
found = (Path("/dev/shm/larger_f/found") / name).read_text(encoding="utf-8").split("\n")
changed = set()
for tag, _, _, first, last in difflib.SequenceMatcher(None, found, lines, autojunk=False).get_opcodes():
    if tag != "equal":
        changed.update(range(first, max(last, first + 1)))
MARK = re.compile(r"(\s*)(- |\* |\d+\. )")
CODE = r"``[^`]{1,60}``|`[^`]{1,60} <[^>`]{1,60}>`__|(?<!`)`[^`]{1,60}`(?!`)" if name.endswith(".rst") else r"`[^`]{1,60}`"


def is_text(line):
    return bool(line.strip()) and not line.lstrip().startswith(("|", "```", ".. ", "#"))


blocks, n, fenced = [], 0, False
while n < len(lines):
    if lines[n].startswith("```"):
        fenced = not fenced
    if fenced or not is_text(lines[n]) or (name.endswith(".md") and lines[n].startswith("    ") and not MARK.match(lines[n])):
        n += 1
        continue
    begin, mark = n, MARK.match(lines[n])
    lead = mark.group(0) if mark else re.match(r"\s*", lines[n]).group(0)
    rest = " " * len(lead)
    n += 1
    while n < len(lines) and is_text(lines[n]) and lines[n].startswith(rest) and not MARK.match(lines[n]):
        n += 1
    blocks.append((begin, n, lead, rest))
done = 0
for begin, end, lead, rest in reversed(blocks):
    if not changed & set(range(begin, end)):
        continue
    short = [i for i in range(begin, end - 1) if len(lines[i]) + 1 + len(lines[i + 1].split()[0]) <= width - 6]
    long = [i for i in range(begin, end) if len(lines[i]) > width]
    if not short and not long:
        continue
    before = "".join("".join(lines[begin:end]).split())
    words = " ".join(line.strip() for line in lines[begin:end])[len(lead.strip()):].strip()
    words = re.sub(CODE, lambda m: m.group(0).replace(" ", "\0"), words)
    new = textwrap.wrap(words, width, initial_indent=lead, subsequent_indent=rest, break_long_words=False, break_on_hyphens=False)
    new = [line.replace("\0", " ") for line in new]
    assert "".join("".join(new).split()) == before, lines[begin]
    lines[begin:end] = new
    done += 1
    print(f"line {begin + 1}: {lines[begin][:100]}")
print(done, "paragraphs of", name)
if write:
    path.write_text("\n".join(lines), encoding="utf-8")
