"""Replace the text of a file between two marker lines (start kept out, end kept) by a part file."""
import sys
from pathlib import Path

target, start, end, part = sys.argv[1:5]
text = Path(target).read_text()
i = text.index(start)
j = text.index(end, i + len(start))
assert text.count(start) == 1 and text.count(end) >= 1, (text.count(start), text.count(end))
new = text[:i] + Path(part).read_text() + text[j:]
Path(target).write_text(new)
print("replaced", j - i, "characters by", len(Path(part).read_text()))
