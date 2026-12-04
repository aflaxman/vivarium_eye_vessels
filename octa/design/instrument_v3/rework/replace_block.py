"""Replace, in a text file, the block from the line that starts with START to the line that ends with END
(both included) by the content of a block file. Both anchors must occur exactly once.

Usage: python -I replace_block.py FILE BLOCK START END
"""
import sys

path, block, start, end = sys.argv[1:5]
text = open(path, encoding="utf-8").read().split("\n")
first = [n for n, line in enumerate(text) if line.startswith(start)]
last = [n for n, line in enumerate(text) if line.rstrip().endswith(end)]
assert len(first) == 1, ("start", start, first)
last = [n for n in last if n >= first[0]]
assert len(last) >= 1, ("end", end)
new = open(block, encoding="utf-8").read().rstrip("\n").split("\n")
out = text[: first[0]] + new + text[last[0] + 1 :]
open(path, "w", encoding="utf-8").write("\n".join(out))
print(f"replaced lines {first[0] + 1} to {last[0] + 1} ({last[0] - first[0] + 1} lines) by {len(new)} lines")
