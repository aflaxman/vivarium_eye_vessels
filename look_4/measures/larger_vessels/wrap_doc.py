"""Wrap a paragraph of a docstring again: python wrap_doc.py FILE 'words in it' WIDTH  (the paragraph is the run of lines of one indent; an item keeps its hanging indent)"""
import re, sys, textwrap
from pathlib import Path
p, words, width = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
L = p.read_text(encoding="utf-8").split("\n")
at = [i for i, l in enumerate(L) if words in l]
assert len(at) == 1, at
i = at[0]
indent = lambda s: len(s) - len(s.lstrip())
item = lambda s: re.match(r"\s*- ", s) is not None
a = i
while L[a - 1].strip() and not item(L[a]) and not L[a].lstrip().startswith('"""') and not L[a - 1].rstrip().endswith('"""'): a -= 1
b = i
while L[b + 1].strip() and not item(L[b + 1]) and not L[b].rstrip().endswith('"""') and indent(L[b + 1]) >= (indent(L[a]) if not item(L[a]) else indent(L[a]) + 2): b += 1
first = re.match(r"\s*(- |\"\"\")?", L[a]).group(0)
rest = " " * (indent(L[a]) + (2 if item(L[a]) else 0))
text = " ".join(" ".join(x.strip() for x in L[a:b + 1])[len(first.strip()) + (1 if item(L[a]) else 0):].split())
out = textwrap.wrap(text, width, initial_indent=first, subsequent_indent=rest, break_long_words=False, break_on_hyphens=False)
L[a:b + 1] = out
p.write_text("\n".join(L), encoding="utf-8")
print(a + 1, b + 1, len(out)); print("\n".join(out))
