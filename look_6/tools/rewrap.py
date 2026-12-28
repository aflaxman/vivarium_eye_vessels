"""rewrap.py FILE WIDTH TEXT [TEXT…]: the paragraphs or list items of a Markdown file that hold one of the texts in a line and have a line longer than WIDTH are wrapped anew."""
import re, sys, textwrap
path, width, wanted = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
lines = open(path, encoding="utf-8").read().split("\n")
out, i, done, code = [], 0, 0, False
def starts(l): return re.match(r"\s*([-*]|\d+\.)\s", l)
while i < len(lines):
    l = lines[i]
    if l.lstrip().startswith("```"): code = not code
    if code or not l.strip() or l.lstrip().startswith(("|", "#", "```", "<", "![")):
        out.append(l); i += 1; continue
    j = i + 1
    while j < len(lines) and lines[j].strip() and not starts(lines[j]) and not lines[j].lstrip().startswith(("|", "#", "```", "<", "![")): j += 1
    block = lines[i:j]
    if any(len(b) > width for b in block) and any(w in b for w in wanted for b in block):
        first = re.match(r"(\s*)((?:[-*]|\d+\.)\s+)?", block[0]); lead = first.group(1); mark = first.group(2) or ""
        rest = re.match(r"\s*", block[1]).group(0) if len(block) > 1 else lead + " " * len(mark)
        text = " ".join(b.strip() for b in block)
        new = textwrap.wrap(text[len(mark):] if mark else text, width, initial_indent=lead + mark, subsequent_indent=rest, break_long_words=False, break_on_hyphens=False)
        assert " ".join(n.strip() for n in new).split() == text.split()
        out += new; done += 1; print("wrapped at", i + 1)
    else: out += block
    i = j
open(path, "w", encoding="utf-8").write("\n".join(out)); print(done, "blocks")
