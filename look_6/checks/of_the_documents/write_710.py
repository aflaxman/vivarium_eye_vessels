"""Write the columns of the new beds in the table of 7.10 anew, each cell with the decimals that it had.

write_710.py DOC FOLDER EYES : FOLDER holds rows_<eye>.json."""
import json
import os
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from rows_now import NAMES, value  # noqa: E402

doc, out, eyes = Path(sys.argv[1]), Path(sys.argv[2]), [int(e) for e in sys.argv[3].split(",")]
rows = [r for e in eyes for r in json.loads((out / f"rows_{e}.json").read_text())]
text = doc.read_text(encoding="utf-8")
a, b = text.index("### 7.10"), text.index("### 7.11")
head, part, tail = text[:a], text[a:b], text[b:]


def cell(old, new):
    places = len(old.split(".")[1]) if "." in old else 0
    said = f"{new:.{places}f}"
    return said[1:] if said.startswith("-") and float(said) == 0 else said


lines, key, changed = part.split("\n"), None, 0
for i, line in enumerate(lines):
    if not line.startswith("|") or line.startswith("|---") or "What is read" in line:
        continue
    cells = [c.strip() for c in line.strip("|").split("|")]
    if cells[0]:
        named = re.search(r"\(`(\w[\w.]*)`\)", cells[0])
        key = named.group(1) if named else "QUOTIENT"
    if cells[1] not in NAMES:
        continue
    for column, preset in ((3, "plex_3mm"), (4, "plex_3mm_matched")):
        values = [value(r, NAMES[cells[1]], key) for r in rows if r["preset"] == preset and not r["drawn"]]
        assert len(values) == 3 * len(eyes), (key, len(values))
        new = cell(cells[column], float(np.nanmedian(values)))
        if new != cells[column]:
            print(f"{key:28}{cells[1]:12}{preset:18}{cells[column]:>9} -> {new:>9}   real {cells[5]}")
            changed += 1
        cells[column] = new
    lines[i] = "| " + " | ".join(cells) + " |" if cells[0] else "| | " + " | ".join(cells[1:]) + " |"
if os.environ.get("WRITE"):
    doc.write_text(head + "\n".join(lines) + tail, encoding="utf-8")
print(changed, "cells")
