"""Wrap the changed paragraphs of a text again:  rewrap.py FILE WIDTH FIRST_WORDS [...]
A paragraph is named by the beginning of its first line (as it stands, blanks and all); it ends before an empty line, before the next
bullet of its level or before a line that is less indented than its second one. Words stay as they are."""
import re
import sys
import textwrap
from pathlib import Path

path, width = Path(sys.argv[1]), int(sys.argv[2])
lines = path.read_text(encoding="utf-8").split("\n")
for first in sys.argv[3:]:
    found = [n for n, line in enumerate(lines) if line.startswith(first)]
    if len(found) != 1:
        sys.exit(f"{first!r} begins {len(found)} lines")
    begin = found[0]
    lead = re.match(r"\s*(?:- |\d+\. |\* )?", lines[begin]).group(0)
    rest = " " * len(lead) if lead.strip() else re.match(r"\s*", lines[begin]).group(0)
    end = begin + 1
    while end < len(lines) and lines[end].strip() and '"""' not in lines[end] and lines[end].startswith(rest) and not re.match(re.escape(rest) + r"(?:- |\d+\. |\| )", lines[end]):
        end += 1
    words = " ".join(line.strip() for line in lines[begin:end])[len(lead.strip()) :].strip()
    lines[begin:end] = textwrap.wrap(words, width, initial_indent=lead, subsequent_indent=rest, break_long_words=False, break_on_hyphens=False)
made = "\n".join(lines)
if path.suffix == ".py":
    # nothing but blanks may change, and no line of code
    import ast

    def code(of):
        tree = ast.parse(of)
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                node.value = " ".join(node.value.split())
        return ast.dump(tree)

    assert code(made) == code(path.read_text(encoding="utf-8")), "more than blanks changed"
path.write_text(made, encoding="utf-8")
