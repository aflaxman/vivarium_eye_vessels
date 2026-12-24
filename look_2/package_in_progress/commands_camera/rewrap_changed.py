"""Wrap again the paragraphs of a document that this work changed and that have a line which ends too early:
    rewrap_changed.py DOCUMENT WIDTH [--write]      (run in the work tree; words stay as they are)"""
import re
import subprocess
import sys
import textwrap
from pathlib import Path

name, width, write = sys.argv[1], int(sys.argv[2]), "--write" in sys.argv
path = Path(name)
lines = path.read_text(encoding="utf-8").split("\n")
diff = subprocess.run(["git", "diff", "-U0", name], capture_output=True, text=True, check=True).stdout
changed = set()
for start, count in re.findall(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@", diff, re.M):
    first, many = int(start) - 1, int(count or 1)
    changed.update(range(first, first + many))
BULLET = re.compile(r"(\s*)(- |\d+\. )")


def is_text(line):
    return bool(line.strip()) and not line.lstrip().startswith("|") and not line.startswith(("#", "    ", "```"))


blocks, n = [], 0
while n < len(lines):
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
    blocks.append((begin, n, lead, rest))
done = 0
for begin, end, lead, rest in reversed(blocks):
    if not changed & set(range(begin, end)):
        continue
    short = [i for i in range(begin, end - 1) if len(lines[i]) + 1 + len(lines[i + 1].split()[0]) <= width - 4]
    long = [i for i in range(begin, end) if len(lines[i]) > width + 1]
    if not short and not long:
        continue
    words = " ".join(line.strip() for line in lines[begin:end])[len(lead.strip()):].strip()
    lines[begin:end] = textwrap.wrap(words, width, initial_indent=lead, subsequent_indent=rest, break_long_words=False, break_on_hyphens=False)
    done += 1
    print(f"line {begin + 1}: {lines[begin][:90]}")
print(done, "paragraphs")
if write:
    path.write_text("\n".join(lines), encoding="utf-8")
