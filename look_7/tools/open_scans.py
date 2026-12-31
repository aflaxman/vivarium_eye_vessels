"""The open scans of the AROMA set (Szwarcberg et al., Zenodo 2026, doi:10.5281/zenodo.18258095, CC BY 4.0), and no other.

    python -I open_scans.py AROMA.zip SPLITS.json OUT_DIR

Reads the list of names and the two tables of grades of the archive, numbers the 3 mm scans graded Good as the split of
3 December did (good000 ...: the folder names are codes of subjects and are written nowhere), holds that the numbering gives
the lists of the split again, and takes the pictures of the 73 scans of the list "fit" out of the archive: superficial,
deep (projections removed) and whole retina. No file of another scan is opened.
"""
import io
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
MARKS = {"superficial": "sn0000_SuperficialAngioEnface__", "deep": "sn0000_DeepAngioEnfaceProjectionRemoved__", "retina": "sn0000_RetinaAngioEnface__"}


def rows_of(data: bytes) -> list[dict]:
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        strings = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ElementTree.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", NS):
                strings.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
        sheet = ElementTree.fromstring(z.read("xl/worksheets/sheet1.xml"))
    rows = []
    for row in sheet.iter("{%s}row" % NS["m"]):
        values = {}
        for c in row.findall("m:c", NS):
            v = c.find("m:v", NS)
            if v is None or v.text is None:
                continue
            values[re.match(r"[A-Z]+", c.get("r")).group(0)] = strings[int(v.text)] if c.get("t") == "s" else v.text
        rows.append(values)
    return rows


def eye_code(folder: str) -> str:
    kind = re.sub(r"[A-Z]", "A", re.sub(r"[0-9]", "9", folder))
    if kind == "AAAA 9-999 9x9":
        return folder[:-4]
    if kind == "AAAA99999-A9":
        return folder[:-3]
    return folder


def main() -> None:
    archive, splits, out = sys.argv[1], json.loads(Path(sys.argv[2]).read_text())["parts"]["aroma"], Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as z:
        names = z.namelist()
        grades: dict[str, str] = {}
        motion: dict[str, str] = {}
        for table in ("artefacts_labels.xlsx", "artefacts_labels_testing_set.xlsx"):
            found = [n for n in names if n.split("/")[-1] == table and "__MACOSX" not in n]
            assert len(found) == 1, (table, len(found))
            rows = rows_of(z.read(found[0]))
            header = {v: k for k, v in rows[0].items()}
            key, quality, moved = header.get("ID ARI-Network", "A"), header.get("Global quality"), header.get("Motion / blink")
            for row in rows[1:]:
                if key in row and row.get(quality) in ("Good", "Sufficient", "Poor"):
                    grades[row[key].strip()] = row[quality]
                    motion[row[key].strip()] = row.get(moved)
        folders: dict[tuple[str, str], list[str]] = {}
        for n in names:
            if "__MACOSX" in n or not n.lower().endswith(".png"):
                continue
            parts = n.split("/")
            for part in ("AROMA_train", "AROMA_test"):
                if part in parts and parts.index(part) == len(parts) - 3:
                    folders.setdefault((part, parts[-2]), []).append(n)
        good = []
        for part in ("AROMA_train", "AROMA_test"):
            for folder in sorted(f for p, f in folders if p == part):
                files = [n for n in folders[(part, folder)] if "(3mmx3mm)" in n]
                slabs = {}
                for slab, mark in MARKS.items():
                    match = [n for n in files if mark in n.split("/")[-1] and "Overlay" not in n.split("/")[-1]]
                    if match:
                        slabs[slab] = match[0]
                if "superficial" not in slabs or grades.get(folder.strip()) != "Good":
                    continue
                good.append({"folder": folder, "slabs": slabs, "motion": motion.get(folder.strip()), "eye": "OD" if "_OD_" in slabs["superficial"] else "OS" if "_OS_" in slabs["superficial"] else "?"})
        for k, item in enumerate(good):
            item["key"] = f"good{k:03d}"
        order = sorted(good, key=lambda item: eye_code(item["folder"]))
        fit = sorted(item["key"] for i, item in enumerate(order) if i % 3 != 2)
        check = sorted(item["key"] for i, item in enumerate(order) if i % 3 == 2)
        print(len(good), "scans of 3 mm graded Good; the lists come out again:", fit == splits["fit"], check == splits["check"])
        if fit != splits["fit"] or check != splits["check"]:
            raise SystemExit("the numbering is not that of the split: nothing is taken out")
        taken = {}
        for item in good:
            if item["key"] not in splits["fit"]:
                continue
            for slab, name in item["slabs"].items():
                (out / f"{item['key']}_{slab}.png").write_bytes(z.read(name))
            taken[item["key"]] = {"slabs": sorted(item["slabs"]), "motion": item["motion"], "eye": item["eye"]}
    (out / "open_scans.json").write_text(json.dumps(taken, indent=1))
    print(len(taken), "scans taken out;", sum("deep" in v["slabs"] for v in taken.values()), "with a deep picture")


if __name__ == "__main__":
    main()
