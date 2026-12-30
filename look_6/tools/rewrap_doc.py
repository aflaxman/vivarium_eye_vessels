"""rewrap_doc.py FILE FIRST LAST [WIDTH]: fills the lines FIRST to LAST of a docstring anew, as one paragraph with the indent of its first line
and of its second. A line that ends within ``..`` quotes is kept whole word by word: a quoted name with a space in it is never broken."""
import re, sys, textwrap
path, first, last = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); width = int(sys.argv[4]) if len(sys.argv) > 4 else 94
lines = open(path, encoding="utf-8").read().split("\n"); part = lines[first - 1:last]
begin = re.match(r"\s*", part[0]).group(); after = re.match(r"\s*", part[1]).group() if len(part) > 1 else begin
text = " ".join(v.strip() for v in part)
text = re.sub(r"``[^`]*``", lambda m: m.group().replace(" ", "\0"), text)
new = [v.replace("\0", " ") for v in textwrap.wrap(text, width, initial_indent=begin, subsequent_indent=after, break_long_words=False, break_on_hyphens=False)]
assert " ".join(v.strip() for v in new).split() == " ".join(v.strip() for v in part).split()
lines[first - 1:last] = new; open(path, "w", encoding="utf-8").write("\n".join(lines)); print(path.split("/")[-1], len(part), "->", len(new), "lines, longest", max(map(len, new)))
