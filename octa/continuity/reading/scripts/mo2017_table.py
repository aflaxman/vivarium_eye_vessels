"""Summarise the supplementary data table of Mo et al. 2017 (PLoS One 12:e0169385, S1 Table).

Usage: python -I mo2017_table.py FILE OUT_JSON
For each measure and number of averaged frames: mean over all regions of interest (subjects x five regions) that hold a
value. Derived: end points per mm of skeleton = end points / (density x ROI area), with the ROI taken as 60 x 60 pixels of
a 304-pixel scan over a nominal 3.0 mm (0.592 mm side, 0.3506 mm2); the paper gives the ROI as "~2x2 deg (60x60 pixel)".
"""
import json
import re
import sys
import zipfile
from statistics import mean
from xml.etree import ElementTree as ET

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
ROI_AREA_MM2 = (60 * 3.0 / 304) ** 2


def column_index(reference: str) -> int:
    letters = re.match(r"[A-Z]+", reference).group(0)
    index = 0
    for letter in letters:
        index = index * 26 + ord(letter) - 64
    return index - 1


def sheets(path: str) -> dict[str, list[dict[int, str]]]:
    out: dict[str, list[dict[int, str]]] = {}
    with zipfile.ZipFile(path) as archive:
        shared = []
        root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
        for item in root.findall("m:si", NS):
            shared.append("".join(t.text or "" for t in item.iter("{%s}t" % NS["m"])))
        workbook = ET.fromstring(archive.read("xl/workbook.xml"))
        names = [s.get("name") for s in workbook.find("m:sheets", NS)]
        files = sorted((n for n in archive.namelist() if re.fullmatch(r"xl/worksheets/sheet\d+\.xml", n)),
                       key=lambda n: int(re.search(r"\d+", n.split("/")[-1]).group(0)))
        for name, file in zip(names, files):
            rows = []
            for row in ET.fromstring(archive.read(file)).find("m:sheetData", NS).findall("m:row", NS):
                cells = {}
                for cell in row.findall("m:c", NS):
                    value = cell.find("m:v", NS)
                    text = "" if value is None else value.text or ""
                    if cell.get("t") == "s" and text:
                        text = shared[int(text)]
                    cells[column_index(cell.get("r"))] = text
                rows.append(cells)
            out[name] = rows
    return out


def table(rows: list[dict[int, str]]) -> dict[str, dict[int, list[float]]]:
    header = next(r for r in rows if r.get(0, "").strip().upper() == "SUBJECT")
    columns = {i: h.strip() for i, h in header.items() if re.fullmatch(r"[A-Z]+ \d+f", h.strip())}
    data: dict[str, dict[int, list[float]]] = {}
    for row in rows[rows.index(header) + 1:]:
        if not re.fullmatch(r"\d+", row.get(0, "").strip()):
            continue
        for i, label in columns.items():
            region, frames = label.split()
            try:
                value = float(row.get(i, ""))
            except ValueError:
                continue
            data.setdefault(region, {}).setdefault(int(frames[:-1]), []).append(value)
    return data


def main() -> None:
    book = sheets(sys.argv[1])
    result: dict[str, dict] = {"roi_area_mm2_assumed": round(ROI_AREA_MM2, 4)}
    tables = {key: table(rows) for key, rows in book.items() if not key.startswith("F.")}
    for key, data in tables.items():
        pooled = {n: mean(v for region in data.values() for v in region.get(n, [])) for n in range(1, 11)}
        counts = {n: sum(len(region.get(n, [])) for region in data.values()) for n in (1, 5, 10)}
        result[key] = {"mean_by_frames": {n: round(pooled[n], 3) for n in pooled}, "n_rois": counts,
                       "by_region_1_5_10": {r: [round(mean(d[n]), 2) for n in (1, 5, 10)] for r, d in data.items()}}
    ends = result["B. Number of Endpoints"]["mean_by_frames"]
    density = result["D. Capillary Density"]["mean_by_frames"]
    result["derived_end_points_per_mm_of_skeleton"] = {n: round(ends[n] / (density[n] * ROI_AREA_MM2), 2) for n in ends}
    result["derived_end_points_per_mm2"] = {n: round(ends[n] / ROI_AREA_MM2, 1) for n in ends}
    with open(sys.argv[2], "w") as handle:
        json.dump(result, handle, indent=1)
    for key, value in result.items():
        print(key, json.dumps(value)[:600])


if __name__ == "__main__":
    main()
