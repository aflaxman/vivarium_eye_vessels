"""Print the passages of a text file that hold a pattern, with context.

Usage: python -I ctx.py FILE PATTERN [WIDTH] [MAXHITS]
PATTERN is a regular expression (case-insensitive). WIDTH is the number of characters on each side (default 300).
"""
import re
import sys
from pathlib import Path


def main() -> None:
    text = Path(sys.argv[1]).read_text(errors="replace")
    pattern = re.compile(sys.argv[2], flags=re.I)
    width = int(sys.argv[3]) if len(sys.argv) > 3 else 300
    limit = int(sys.argv[4]) if len(sys.argv) > 4 else 40
    last_end = -1
    shown = 0
    for found in pattern.finditer(text):
        if found.start() < last_end:
            continue
        start, end = max(0, found.start() - width), min(len(text), found.end() + width)
        print(f"--- at {found.start()} ---")
        print(text[start:end].replace("\n", " / "))
        last_end = end
        shown += 1
        if shown >= limit:
            print("... more hits not shown")
            break
    if not shown:
        print("no hit")


if __name__ == "__main__":
    main()
