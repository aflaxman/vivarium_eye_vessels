"""write_711.py DOC FOLDER FIT TWELVE ELEVEN: the first two columns and the spread of the drawn scans in the table of 7.11, each cell with the
decimals that it had: the medians over the nominal scans of plex_3mm_export of the eyes FIT and TWELVE, and the robust standard deviation
between the drawn scans of the eyes ELEVEN. With WRITE=1 in the environment the document is written."""
import json, os, re, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
from rows_now import NAMES, value
doc, out = Path(sys.argv[1]), Path(sys.argv[2])
fit, twelve, eleven = ([int(e) for e in a.split(",")] for a in sys.argv[3:6])
rows = {e: json.loads((out / f"rows_{e}.json").read_text()) for e in {*fit, *twelve, *eleven}}
def of(eyes, drawn): return [r for e in eyes for r in rows[e] if r["preset"] == "plex_3mm_export" and bool(r["drawn"]) == drawn]
A, B, D = of(fit, False), of(twelve, False), of(eleven, True)
print(len(A), len(B), len(D), "scans")
text = doc.read_text(encoding="utf-8"); a = text.index("### 7.11"); b = text.index("\n### 7.12", a); head, part, tail = text[:a], text[a:b], text[b:]
def cell(old, new):
    places = len(old.split(".")[1]) if "." in old else 0
    said = f"{new:.{places}f}"; return said[1:] if said.startswith("-") and float(said) == 0 else said
lines, key, changed, ratios = part.split("\n"), None, 0, []
for i, line in enumerate(lines):
    if not line.startswith("|") or line.startswith("|---") or "What is read" in line: continue
    cells = [c.strip() for c in line.strip("|").split("|")]
    if cells[0]:
        named = re.search(r"\(`(\w[\w.]*)`\)", cells[0]); key = named.group(1) if named else "QUOTIENT"
    s = NAMES[cells[1]]; q = np.nanpercentile([value(r, s, key) for r in D], (25, 75))
    new = [cell(cells[2], np.nanmedian([value(r, s, key) for r in A])), cell(cells[3], np.nanmedian([value(r, s, key) for r in B])), cell(cells[5], (q[1] - q[0]) / 1.349)]
    for column, n in zip((2, 3, 5), new):
        if n != cells[column]:
            changed += 1; print(f"{key:28}{cells[1]:13}{('fit', 'twelve', '', 'spread')[column - 2]:8}{cells[column]:>9} -> {n:>9}   real {cells[4]} +- {cells[6]}")
        cells[column] = n
    if s != "retina" and cells[6] != "-": ratios.append(((q[1] - q[0]) / 1.349 / float(cells[6]), key, s))
    lines[i] = ("| " if cells[0] else "|  | ") + " | ".join(cells if cells[0] else cells[1:]) + " |"
r = np.array([x[0] for x in ratios]); print(changed, "cells;", len(r), "rows of the two single slabs with a spread; the drawn over the real: median %.3f" % np.median(r))
print("widest", [(round(x, 2), k, s) for x, k, s in sorted(ratios)[::-1][:6]], "narrowest", [(round(x, 2), k, s) for x, k, s in sorted(ratios)[:4]])
if os.environ.get("WRITE"): doc.write_text(head + "\n".join(lines) + tail, encoding="utf-8")
