"""Human grades of motion in AROMA (0 to 3 per scan) against the line detector of measure.py.

    python -I aroma_grades.py REAL_MEASURES.json OUT.json

The grade table is an .xlsx file: read here as zipped XML with the standard library only.
"""

from __future__ import annotations

import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import realdata

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def read_sheet(path: Path) -> list[list[str]]:
    with zipfile.ZipFile(path) as archive:
        strings = []
        if "xl/sharedStrings.xml" in archive.namelist():
            root = ElementTree.fromstring(archive.read("xl/sharedStrings.xml"))
            for item in root.findall("m:si", NS):
                strings.append("".join(t.text or "" for t in item.iter("{%s}t" % NS["m"])))
        sheet = ElementTree.fromstring(archive.read("xl/worksheets/sheet1.xml"))
    rows = []
    for row in sheet.iter("{%s}row" % NS["m"]):
        cells = {}
        for cell in row.findall("m:c", NS):
            column = re.match(r"[A-Z]+", cell.attrib["r"]).group(0)
            value = cell.find("m:v", NS)
            text = "" if value is None else value.text
            if cell.attrib.get("t") == "s" and text != "":
                text = strings[int(text)]
            cells[column] = text
        rows.append(cells)
    columns = sorted({c for r in rows for c in r}, key=lambda c: (len(c), c))
    return [[r.get(c, "") for c in columns] for r in rows]


def main() -> None:
    real = json.loads(Path(sys.argv[1]).read_text())
    tables = []
    for name in ("artefacts_labels.xlsx", "artefacts_labels_testing_set.xlsx"):
        tables.append(read_sheet(realdata.DATA / "aroma/unpacked" / name))
    header = tables[0][0]
    print("columns:", header)
    motion_column = next(i for i, h in enumerate(header) if "motion" in h.lower() or "blink" in h.lower())
    grades = {}
    for table in tables:
        for row in table[1:]:
            if row[0]:
                text = row[motion_column].strip()
                grades[row[0].strip()] = float(text) if text else 0.0  # an empty cell is grade 0
    out = {"column": header[motion_column], "scans_graded": len(grades)}
    for field in ("3mm", "6mm"):
        per_picture = real["sets"][f"plex_{field}_superficial_aroma"]["per_picture"]
        rows = [(grades[k], v["lines.rows.events"], v["lines.cols.events"]) for k, v in per_picture.items() if k in grades]
        rows = np.array(rows)
        block = {"matched": int(len(rows))}
        for grade in sorted(set(rows[:, 0])):
            pick = rows[:, 0] == grade
            block[f"grade_{int(grade)}"] = {
                "scans": int(pick.sum()),
                "row_events_mean": float(rows[pick, 1].mean()),
                "share_with_row_event": float((rows[pick, 1] > 0).mean()),
                "col_events_mean": float(rows[pick, 2].mean()),
            }
        block["share_graded_motion"] = float((rows[:, 0] > 0).mean())
        out[field] = block
    Path(sys.argv[2]).write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
