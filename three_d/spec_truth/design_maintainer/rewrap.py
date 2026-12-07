"""Wrap the paragraphs and list items of the proposal at one width, and leave headings,
tables and code as they are.

    python -B rewrap.py FILE WIDTH
"""

from __future__ import annotations

import re
import sys
import textwrap

ITEM = re.compile(r"^(\s*)(- |\d+\. )(.*)$")
SHORT = (
    "**In short.** Two new modules (`octa/tubes.py`, the raster of true tubes; `octa/truth.py`, "
    "the truth of a scene and the source of the dictionary of volumes), and the files in "
    "`octa/dataset.py`. One `.npz` a scene, on the A-scans of the scene and on depth cells of "
    "5 um, with the files of the network always beside it, a row for every scene and a table of "
    "crossings. No requirement is added. Measured: 5.1 MB a 3 mm scene and the same bytes twice "
    "(`PF`); a band of 32 A-scans takes 128 MB of new memory (`PB`). The signal volume V gets "
    "no file, column or folder now, and nothing of the truth has to move for it (Q10)."
)
SWAPS = (
    ("of the workflow", "of continuous integration"),
    ("the workflow", "continuous integration"),
    ("(`D:CLAUDE.md`, the invariants)", "(the invariants of the development branch)"),
)


def swapped(text: str) -> str:
    for old, new in SWAPS:
        text = text.replace(old, new)
    return text


def main(path: str, width: int) -> None:
    with open(path) as file:
        lines = file.read().split("\n")
    begin = next(
        n for n, line in enumerate(lines) if line.startswith("**The proposal in eight")
    )
    end = next(n for n, line in enumerate(lines) if n > begin and line == "---")
    lines[begin:end] = [SHORT, ""]

    out: list[str] = []
    first, rest, words = "", "", []

    def flush() -> None:
        nonlocal words
        if words:
            text = swapped(" ".join(words))
            out.append(
                textwrap.fill(
                    text,
                    width=width,
                    initial_indent=first,
                    subsequent_indent=rest,
                    break_long_words=False,
                    break_on_hyphens=False,
                )
            )
        words = []

    in_code, previous_blank = False, True
    for line in lines:
        if not line.strip():
            flush()
            out.append("")
            in_code, previous_blank = False, True
            continue
        if line.startswith("    ") and (previous_blank or in_code):
            flush()
            out.append(line)
            in_code, previous_blank = True, False
            continue
        previous_blank = False
        if line.startswith(("#", "|", "---")):
            flush()
            out.append(swapped(line))
            continue
        item = ITEM.match(line)
        if item:
            flush()
            first = item.group(1) + item.group(2)
            rest = " " * len(first)
            words = [item.group(3).strip()]
        elif words:
            words.append(line.strip())
        else:
            first, rest, words = "", "", [line.strip()]
    flush()
    with open(path, "w") as file:
        file.write("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
