"""wrap_changed.py OLD NEW WIDTH [write]: the paragraphs and list items of the Markdown file NEW that are not in OLD word for word and
have a line longer than WIDTH, or a line (not the last) into which the first word of the next would have gone, are wrapped anew."""
import re, sys, textwrap
old, path, width, write = open(sys.argv[1], encoding="utf-8").read(), sys.argv[2], int(sys.argv[3]), len(sys.argv) > 4
SPECIAL = ("|", "#", "```", "<", "![", "$$")
def starts(l): return re.match(r"\s*([-*]|\d+\.)\s", l)
def blocks(text):
    lines, i, code, formula = text.split("\n"), 0, False, False
    while i < len(lines):
        l = lines[i]
        # a block that begins after an empty line with four spaces or more and no list mark is a formula: it ends at a line with fewer
        if l.strip(): formula = l.startswith("    ") and (formula or (i > 0 and not lines[i - 1].strip() and not starts(l) and sys.argv[2].endswith(".md")))
        if formula and l.strip(): yield i, [l], False; i += 1; continue
        if l.lstrip().startswith("```"): code = not code; yield i, [l], False; i += 1; continue
        if code or not l.strip() or l.lstrip().startswith(SPECIAL): yield i, [l], False; i += 1; continue
        j = i + 1
        while j < len(lines) and lines[j].strip() and not starts(lines[j]) and not lines[j].lstrip().startswith(SPECIAL): j += 1
        yield i, lines[i:j], True; i = j
had = {"\n".join(b) for _, b, prose in blocks(old) if prose}
out, done = [], 0
for at, b, prose in blocks(open(path, encoding="utf-8").read()):
    indented = prose and re.match(r"\s{4,}\S", b[0]) and not starts(b[0])
    if not prose or indented or "\n".join(b) in had: out += b; continue
    loose = any(len(x) + 1 + len(y.split()[0]) <= width - 3 for x, y in zip(b[:-1], b[1:]))
    if not loose and all(len(x) <= width for x in b): out += b; continue
    first = re.match(r"(\s*)((?:[-*]|\d+\.)\s+)?", b[0]); lead, mark = first.group(1), first.group(2) or ""
    rest = re.match(r"\s*", b[1]).group(0) if len(b) > 1 else lead + " " * len(mark)
    text = " ".join(x.strip() for x in b)
    new = textwrap.wrap(text[len(mark):] if mark else text, width, initial_indent=lead + mark, subsequent_indent=rest, break_long_words=False, break_on_hyphens=False)
    assert " ".join(n.strip() for n in new).split() == text.split()
    done += 1; print(at + 1, len(b), "->", len(new), b[0][:90]); out += new
print(done, "blocks")
if write: open(path, "w", encoding="utf-8").write("\n".join(out))
