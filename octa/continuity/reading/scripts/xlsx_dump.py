"""Dump the sheets of an .xlsx file as rows of text with the standard library only.

Usage: python -I xlsx_dump.py FILE [MAXROWS]
The file is treated as data: it is unzipped in memory and its XML parsed; nothing in it is executed.
"""
import re
import sys
import zipfile
from xml.etree import ElementTree as ET

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def column_index(reference: str) -> int:
    letters = re.match(r"[A-Z]+", reference).group(0)
    index = 0
    for letter in letters:
        index = index * 26 + ord(letter) - 64
    return index - 1


def main() -> None:
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    with zipfile.ZipFile(sys.argv[1]) as archive:
        names = archive.namelist()
        shared: list[str] = []
        if "xl/sharedStrings.xml" in names:
            root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            for item in root.findall("m:si", NS):
                shared.append("".join(t.text or "" for t in item.iter("{%s}t" % NS["m"])))
        workbook = ET.fromstring(archive.read("xl/workbook.xml"))
        sheet_names = [s.get("name") for s in workbook.find("m:sheets", NS)]
        sheet_files = sorted((n for n in names if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n)),
                             key=lambda n: int(re.search(r"\d+", n.split("/")[-1]).group(0)))
        for name, path in zip(sheet_names, sheet_files):
            root = ET.fromstring(archive.read(path))
            rows = root.find("m:sheetData", NS).findall("m:row", NS)
            print(f"=== sheet {name!r}: {len(rows)} rows")
            for row in rows[:limit]:
                cells: dict[int, str] = {}
                for cell in row.findall("m:c", NS):
                    value = cell.find("m:v", NS)
                    text = "" if value is None else value.text or ""
                    if cell.get("t") == "s" and text:
                        text = shared[int(text)]
                    cells[column_index(cell.get("r"))] = text
                if cells:
                    width = max(cells) + 1
                    print(" | ".join(cells.get(i, "")[:14] for i in range(width)))


if __name__ == "__main__":
    main()
