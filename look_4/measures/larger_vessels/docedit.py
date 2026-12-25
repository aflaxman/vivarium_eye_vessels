"""Edits of the documents by their words: edit(FILE, [(old, new), ...]) finds old whatever the breaks of its lines, once, puts new in its place and wraps the paragraph again."""
import re, textwrap
WIDTH = 98
ITEM = re.compile(r"^(\s*)([-*] |\d+\. )")
def _para(lines, i):
    """first and last line of the paragraph or item that holds line i"""
    a = i
    while a > 0 and lines[a - 1].strip() and not ITEM.match(lines[a]) and not lines[a].startswith(("|", "#")): a -= 1
    b = i
    while b + 1 < len(lines) and lines[b + 1].strip() and not ITEM.match(lines[b + 1]) and not lines[b + 1].startswith(("|", "#")): b += 1
    return a, b
def wrap(text, width=WIDTH):
    m = ITEM.match(text); first = m.group(0) if m else re.match(r"\s*", text).group(0); body = " ".join(text[len(first):].split())
    rest = " " * len(first)
    return "\n".join(textwrap.wrap(body, width, initial_indent=first, subsequent_indent=rest, break_long_words=False, break_on_hyphens=False))
def edit(F, pairs, width=WIDTH):
    t = open(F, encoding="utf-8").read()
    for old, new in pairs:
        pat = r"\s+".join(re.escape(w) for w in old.split()); found = list(re.finditer(pat, t))
        if len(found) != 1: raise SystemExit(f"{F}: {len(found)} times: {old[:140]!r}")
        m = found[0]
        if t[t.rfind("\n", 0, m.start()) + 1] == "|":
            assert "\n" not in new; t = t[:m.start()] + new + t[m.end():]; continue
        MARK = "\x00"; t = t[:m.start()] + MARK + " ".join(new.split("\n\n")[0].split()) + ("\n\n" + new.split("\n\n", 1)[1] if "\n\n" in new else "") + MARK + t[m.end():]
        lines = t.split("\n"); marked = [i for i, l in enumerate(lines) if MARK in l]; i, j = marked[0], marked[-1]
        a, _ = _para(lines, i); _, b = _para(lines, j)
        block = "\n".join(lines[a:b + 1]).replace(MARK, "")
        out = "\n\n".join("\n".join(wrap(item, width) for item in _items(p)) for p in block.split("\n\n"))
        t = "\n".join(lines[:a] + [out] + lines[b + 1:])
    open(F, "w", encoding="utf-8").write(t)
def _items(p):
    """the items of a block of lines"""
    out = []
    for l in p.split("\n"):
        if ITEM.match(l) or not out: out.append(l)
        else: out[-1] += "\n" + l
    return out
