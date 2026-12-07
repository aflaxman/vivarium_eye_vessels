"""Wrap the paragraphs and list items of a Markdown text at a width; headings, tables and
empty lines stay as they are.

Usage: wrap_md.py FILE [WIDTH]
"""

from __future__ import annotations

import re
import sys
import textwrap
from pathlib import Path

ITEM = re.compile(r"^(\s*)((?:[-*]|\d+\.)\s+)")


def wrapped(text: str, width: int) -> list[str]:
    out: list[str] = []
    block: list[str] = []

    def flush() -> None:
        if not block:
            return
        item = ITEM.match(block[0])
        lead = item.group(0) if item else re.match(r"^\s*", block[0]).group(0)
        body = " ".join(line.strip() for line in block)
        if item:
            body = body[len(item.group(2).strip()) :].strip()
        out.extend(
            textwrap.wrap(
                body,
                width=width,
                initial_indent=lead,
                subsequent_indent=" " * len(lead),
                break_long_words=False,
                break_on_hyphens=False,
            )
        )
        block.clear()

    for line in text.split("\n"):
        if not line.strip() or line.startswith("#") or line.lstrip().startswith("|"):
            flush()
            out.append(line)
        elif ITEM.match(line):
            flush()
            block.append(line)
        else:
            block.append(line)
    flush()
    return out


if __name__ == "__main__":
    path = Path(sys.argv[1])
    width = int(sys.argv[2]) if len(sys.argv) > 2 else 118
    lines = wrapped(path.read_text().rstrip("\n"), width)
    path.write_text("\n".join(lines) + "\n")
    print(len(lines), "lines")
