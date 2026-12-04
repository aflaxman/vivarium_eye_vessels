"""Own summary of the supplementary data table of Mo et al. 2017 (PLoS One 12:e0169385, S1 Table).

Usage: python -I mo2017_s1.py XLSX
Prints, per sheet, the first rows as found and the mean over all regions of interest by number of averaged frames.
Written without the earlier summary script: the workbook is read as a zip of XML parts (no spreadsheet library here).
"""
import re
import sys
import zipfile
from statistics import mean, pstdev
from xml.etree import ElementTree as ET

M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def col(ref: str) -> int:
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group(0):
        n = n * 26 + ord(ch) - 64
    return n - 1


def read(path: str) -> dict[str, list[list[object]]]:
    out: dict[str, list[list[object]]] = {}
    with zipfile.ZipFile(path) as z:
        strings = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(M + "si"):
                strings.append("".join(t.text or "" for t in si.iter(M + "t")))
        rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        for s in ET.fromstring(z.read("xl/workbook.xml")).iter(M + "sheet"):
            target = rels[s.get(R + "id")]
            part = "xl/" + target.lstrip("/").removeprefix("xl/")
            rows: list[list[object]] = []
            for row in ET.fromstring(z.read(part)).iter(M + "row"):
                cells: dict[int, object] = {}
                for c in row.iter(M + "c"):
                    v = c.find(M + "v")
                    if v is None or v.text is None:
                        continue
                    if c.get("t") == "s":
                        cells[col(c.get("r"))] = strings[int(v.text)]
                    else:
                        try:
                            cells[col(c.get("r"))] = float(v.text)
                        except ValueError:
                            cells[col(c.get("r"))] = v.text
                width = max(cells) + 1 if cells else 0
                rows.append([cells.get(i) for i in range(width)])
            out[s.get("name")] = rows
    return out


def main() -> None:
    for name, rows in read(sys.argv[1]).items():
        print(f"=== {name}: {len(rows)} rows")
        for r in rows[:3]:
            print("   ", r[:12])
        hi = next((i for i, r in enumerate(rows) if r and isinstance(r[0], str) and r[0].strip().lower().startswith("subject")), None)
        if hi is None:
            continue
        header = rows[hi]
        by_frames: dict[int, list[float]] = {}
        by_region: dict[str, dict[int, list[float]]] = {}
        subjects = 0
        for r in rows[hi + 1:]:
            if not r or not isinstance(r[0], float):
                continue
            subjects += 1
            for label, value in zip(header[1:], r[1:]):
                if not isinstance(label, str) or not isinstance(value, float):
                    continue
                parts = label.split()
                if len(parts) != 2 or not re.fullmatch(r"\d+f", parts[1]):
                    continue
                n = int(parts[1][:-1])
                by_frames.setdefault(n, []).append(value)
                by_region.setdefault(parts[0], {}).setdefault(n, []).append(value)
        print("    subject rows:", subjects, "| values per frame count:", {k: len(v) for k, v in sorted(by_frames.items())})
        print("    mean by frames:", {k: round(mean(v), 3) for k, v in sorted(by_frames.items())})
        print("    SD over ROIs at 1, 5, 10:", {k: round(pstdev(by_frames[k]), 2) for k in (1, 5, 10) if k in by_frames})
        for region, d in by_region.items():
            print(f"    {region}: n={len(d.get(1, []))}", {k: round(mean(v), 2) for k, v in sorted(d.items()) if k in (1, 2, 3, 5, 10)})


if __name__ == "__main__":
    main()
