"""Dump the cells of an .xlsx workbook using only the standard library (zipfile + XML).

usage: xlsx_dump.py FILE.xlsx [--rows=N]
"""
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def main() -> None:
    path = sys.argv[1]
    rows = 30
    for arg in sys.argv[2:]:
        if arg.startswith("--rows="):
            rows = int(arg.split("=")[1])
    with zipfile.ZipFile(path) as book:
        names = book.namelist()
        shared: list[str] = []
        if "xl/sharedStrings.xml" in names:
            root = ET.fromstring(book.read("xl/sharedStrings.xml"))
            for item in root.findall("m:si", NS):
                shared.append("".join(t.text or "" for t in item.iter("{%s}t" % NS["m"])))
        sheets = sorted(n for n in names if re.match(r"xl/worksheets/sheet\d+\.xml", n))
        wb = ET.fromstring(book.read("xl/workbook.xml"))
        sheet_names = [s.get("name") for s in wb.iter("{%s}sheet" % NS["m"])]
        print("sheets:", sheet_names)
        for sheet in sheets:
            root = ET.fromstring(book.read(sheet))
            all_rows = root.findall(".//m:sheetData/m:row", NS)
            print(f"== {sheet}: {len(all_rows)} rows")
            for row in all_rows[:rows]:
                values = []
                for cell in row.findall("m:c", NS):
                    v = cell.find("m:v", NS)
                    inline = cell.find("m:is", NS)
                    text = ""
                    if cell.get("t") == "s" and v is not None:
                        text = shared[int(v.text)]
                    elif inline is not None:
                        text = "".join(t.text or "" for t in inline.iter("{%s}t" % NS["m"]))
                    elif v is not None:
                        text = v.text or ""
                    values.append(f"{cell.get('r')}={text}")
                print("   ", " | ".join(values)[:600])


if __name__ == "__main__":
    main()
