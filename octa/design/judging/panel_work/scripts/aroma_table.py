"""AROMA: scan folders of 3 mm with eye, part and the grades of the label tables (python -I).

Subject codes are never printed: a scan is named by the first 8 hex digits of the SHA-256 of
its folder name.  Writes OUT (json) with one record per 3 mm scan.
"""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

DATA = Path(sys.argv[1])
OUT = Path(sys.argv[2])
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def read_sheet(path: Path) -> list[list[str]]:
    with zipfile.ZipFile(path) as archive:
        strings = []
        if "xl/sharedStrings.xml" in archive.namelist():
            root = ElementTree.fromstring(archive.read("xl/sharedStrings.xml"))
            for item in root.findall("m:si", NS):
                strings.append("".join(t.text or "" for t in item.iter("{%s}t" % NS["m"])))
        names = [n for n in archive.namelist() if n.startswith("xl/worksheets/sheet")]
        sheet = ElementTree.fromstring(archive.read(sorted(names)[0]))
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


def short(name: str) -> str:
    return hashlib.sha256(name.encode()).hexdigest()[:8]


grades = {}
header = None
for name in ("artefacts_labels.xlsx", "artefacts_labels_testing_set.xlsx"):
    table = read_sheet(DATA / "aroma/unpacked" / name)
    print(name, "header:", table[0], "rows:", len(table) - 1)
    header = table[0]
    for row in table[1:]:
        if row[0].strip():
            grades[row[0].strip()] = dict(zip(header[1:], [c.strip() for c in row[1:]]))

records = []
for part in ("AROMA_train", "AROMA_test"):
    for folder in sorted(p for p in (DATA / "aroma/unpacked" / part).iterdir() if p.is_dir()):
        files = [p.name for p in folder.iterdir()]
        sup = [f for f in files if "_SuperficialAngioEnface__" in f]
        deep = [f for f in files if "_DeepAngioEnfaceProjectionRemoved__" in f]
        if not sup:
            continue
        field = "3mm" if "(3mmx3mm)" in sup[0] else "6mm" if "(6mmx6mm)" in sup[0] else "?"
        eye = "OD" if "_OD_" in sup[0] else "OS" if "_OS_" in sup[0] else "?"
        records.append({"id": short(folder.name), "part": part, "field": field, "eye": eye, "n_sup": len(sup), "n_deep": len(deep),
                        "graded": folder.name in grades, "grades": grades.get(folder.name, {})})
print("scans:", len(records), "graded:", sum(r["graded"] for r in records))
from collections import Counter
print(Counter((r["field"], r["eye"], r["part"]) for r in records))
keys = header[1:]
for key in keys:
    print(key, Counter(r["grades"].get(key, "<none>") for r in records if r["field"] == "3mm"))
OUT.write_text(json.dumps(records, indent=1))
