"""Assemble the final instrument specification from the parts in spec_parts/.

A part is Markdown. A line `{{V1 a b}}` is replaced by the lines a to b (1-based, both included) of
version 1 (design/instrument_spec_v1.md), so that text which did not change is carried over character for
character. A line `{{GEN name}}` is replaced by spec_parts/gen/name.md, a table that scripts/tables.py
wrote from the stored numbers of the runs. A line `{{V1DROP a b cols}}` carries table rows of version 1
over without the numbers of the version 1 chain. The parts are joined in the order of their file names.

    python build_spec.py            -> design/instrument_spec.md
"""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DESIGN = HERE.parent.parent
V1 = (DESIGN / "instrument_spec_v1.md").read_text().split("\n")
out = []
for part in sorted((HERE / "spec_parts").glob("p*.md")):
    for line in part.read_text().rstrip("\n").split("\n"):
        m = re.fullmatch(r"\{\{V1 (\d+) (\d+)\}\}", line.strip())
        g = re.fullmatch(r"\{\{GEN (\w+)\}\}", line.strip())
        d = re.fullmatch(r"\{\{V1DROP (\d+) (\d+) ([\d,]+)\}\}", line.strip())
        if d:
            # table rows of version 1 whose cells read "thin / export / chain": the last part is dropped in the
            # named columns (0-based, counted between the bars), because the chain of version 1 is not the
            # chain of this version
            cols = {int(c) for c in d.group(3).split(",")}
            for row in V1[int(d.group(1)) - 1 : int(d.group(2))]:
                cells = row.split(" | ")
                for c in cols:
                    parts = cells[c].rstrip(" |").split(" / ")
                    assert len(parts) == 3, (row, c)
                    cells[c] = " / ".join(parts[:2]) + (" |" if cells[c].rstrip().endswith("|") else "")
                out.append(" | ".join(cells))
        elif m:
            a, b = int(m.group(1)), int(m.group(2))
            out.extend(V1[a - 1 : b])
        elif g:
            out.extend((HERE / "spec_parts" / "gen" / f"{g.group(1)}.md").read_text().rstrip("\n").split("\n"))
        else:
            out.append(line)
    out.append("")
text = "\n".join(out).rstrip("\n") + "\n"
assert "{{" not in text, "an include was not resolved"
(DESIGN / "instrument_spec.md").write_text(text)
print(len(text.split("\n")) - 1, "lines,", len(text.encode()), "bytes")
