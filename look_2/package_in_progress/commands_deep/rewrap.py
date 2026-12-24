"""rewrap.py FILE WIDTH "PHRASE" ["PHRASE" ...]: the paragraphs of a document that hold a phrase, broken anew at WIDTH.
A paragraph is a run of lines that are not empty and do not begin a new point of a list. No word is changed."""
import os
import re
import sys
import textwrap


def point(line):
    return re.match(r"^\s*(?:- |\* |\d+\. )", line)


path, width, phrases = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
lines = open(path, encoding="utf-8").read().split("\n")
for phrase in phrases:
    want = " ".join(phrase.split())
    found = []
    at = 0
    while at < len(lines):
        if not lines[at].strip() or lines[at].lstrip().startswith(("|", "#", "```", ".. ")):
            at += 1
            continue
        end = at + 1
        while end < len(lines) and lines[end].strip() and not point(lines[end]) and not lines[end].startswith(("|", "```")):
            end += 1
        if want in " ".join(" ".join(lines[at:end]).split()):
            found.append((at, end))
        at = end
    if len(found) != 1:
        sys.exit(f"{len(found)} paragraphs hold {phrase!r}")
    a, b = found[0]
    first = lines[a]
    mark = point(first)
    indent = mark.group(0) if mark else re.match(r"^\s*", first).group(0)
    hanging = re.match(r"^\s*", lines[a + 1]).group(0) if b - a > 1 else " " * len(indent)
    words = " ".join(" ".join(lines[a:b]).split())
    if mark:
        words = words[len(mark.group(0).strip()) :].strip()
    # a link and a short piece of code stay on one line
    code_or_link = r"``[^`]{1,60}``|`[^`]{1,60} <[^>`]{1,60}>`__|(?<!`)`[^`]{1,60}`(?!`)" if path.endswith(".rst") else r"`[^`]{1,60}`"
    words = re.sub(code_or_link, lambda m: m.group(0).replace(" ", "\0"), words)
    new = textwrap.wrap(words, width, initial_indent=indent, subsequent_indent=hanging, break_long_words=False, break_on_hyphens=False)
    new = [line.replace("\0", " ") for line in new]
    assert "".join("".join(new).split()) == "".join("".join(lines[a:b]).split()), phrase
    lines[a:b] = new
    print(f"{os.path.basename(path)}:{a + 1}: {b - a} lines -> {len(new)}")
with open(path + ".part", "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
os.replace(path + ".part", path)
