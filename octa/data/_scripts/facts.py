"""Collect counts for the inventory from the unpacked datasets.

usage: facts.py DATA_DIR
"""
import collections
import csv
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
from PIL import Image

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def xlsx_rows(path: str, sheet_index: int = 1) -> list[dict[str, str]]:
    with zipfile.ZipFile(path) as book:
        shared = []
        if "xl/sharedStrings.xml" in book.namelist():
            root = ET.fromstring(book.read("xl/sharedStrings.xml"))
            for item in root.findall("m:si", NS):
                shared.append("".join(t.text or "" for t in item.iter("{%s}t" % NS["m"])))
        root = ET.fromstring(book.read(f"xl/worksheets/sheet{sheet_index}.xml"))
        rows = []
        for row in root.findall(".//m:sheetData/m:row", NS):
            cells = {}
            for cell in row.findall("m:c", NS):
                v = cell.find("m:v", NS)
                text = ""
                if cell.get("t") == "s" and v is not None:
                    text = shared[int(v.text)]
                elif v is not None:
                    text = v.text or ""
                cells[re.sub(r"\d+", "", cell.get("r"))] = text
            rows.append(cells)
        return rows


def main() -> None:
    data = sys.argv[1]

    print("== giarratano")
    root = os.path.join(data, "giarratano_edinburgh", "unpacked", "segmented_images")
    fractions = [float(np.asarray(Image.open(p)).mean()) for p in glob.glob(os.path.join(root, "*.png"))]
    print(f"labels {len(fractions)}; vessel-pixel fraction mean {np.mean(fractions):.3f}, min {np.min(fractions):.3f}, max {np.max(fractions):.3f}")

    print("== octagon")
    root = os.path.join(data, "octagon", "unpacked", "OCTAGON2.0")
    healthy = glob.glob(os.path.join(root, "health_labeled", "*", "*", "*", "angio*.tif"))
    subjects = {tuple(p.split(os.sep)[-4:-2]) for p in healthy}
    kinds = collections.Counter(os.path.basename(p) for p in healthy)
    print(f"healthy images {len(healthy)}; subjects (age range, number) {len(subjects)}; by kind {dict(kinds)}")
    labels = glob.glob(os.path.join(root, "health_labeled", "*", "*", "*", "area*.png"))
    print("healthy FAZ label files", len(labels), dict(collections.Counter(re.sub(r"area\d\w+?_", "", os.path.basename(p)) for p in labels)))
    diabetic = [p for p in glob.glob(os.path.join(root, "diabetic", "*.jpg")) if not p.endswith("_manual.jpg")]
    print("diabetic images", len(diabetic), dict(collections.Counter(re.sub(r"paciente\d+_", "", os.path.basename(p)) for p in diabetic)))

    print("== octa_mosaicking")
    root = os.path.join(data, "octa_mosaicking", "unpacked")
    eyes = {os.path.dirname(p) for p in glob.glob(os.path.join(root, "*", "*", "*.jpeg"))}
    print("eyes", len(eyes), "patients", len({os.path.dirname(e) for e in eyes}), "images", len(glob.glob(os.path.join(root, "*", "*", "*.jpeg"))))

    print("== aroma")
    root = os.path.join(data, "aroma", "unpacked")
    for name in ("artefacts_labels.xlsx", "artefacts_labels_testing_set.xlsx"):
        rows = xlsx_rows(os.path.join(root, name))
        header = rows[0]
        body = [r for r in rows[1:] if r.get("A")]
        quality_col = next(k for k, v in header.items() if v == "Global quality")
        signal_col = next(k for k, v in header.items() if v == "Signal power")
        quality = collections.Counter(r.get(quality_col, "") for r in body)
        signal = collections.Counter(r.get(signal_col, "") for r in body)
        print(name, "rows with an ID:", len(body), "| global quality:", dict(quality), "| signal power:", dict(sorted(signal.items())))
    folders = [os.path.basename(p) for p in glob.glob(os.path.join(root, "AROMA_train", "*"))]
    stems = collections.Counter(re.sub(r"[ _-]?(3x3|6x6|OD|OG|M\d+)$", "", re.sub(r"[ _-](OD|OG)$", "", f)) for f in folders)
    print("train folders", len(folders), "| distinct folder stems (rough count of participants):", len(stems))

    print("== woives")
    root = os.path.join(data, "woives", "unpacked", "WOIVES_v1.0")
    with open(os.path.join(root, "metadata", "eye_metadata.csv"), newline="", encoding="utf-8-sig") as handle:
        eyes = list(csv.DictReader(handle))
    print("eyes", len(eyes), "subjects", len({e["subject_id"] for e in eyes}), "diagnosis:", dict(collections.Counter(e["diagnosis"] for e in eyes)))
    deep = {os.path.splitext(f)[0] for f in os.listdir(os.path.join(root, "Image", "OCTA", "OCTA_deep retina"))}
    print("eyes with deep slab by diagnosis:", dict(collections.Counter(e["diagnosis"] for e in eyes if e["eye_id"] in deep)))
    with open(os.path.join(root, "metadata", "participants.csv"), newline="", encoding="utf-8-sig") as handle:
        people = list(csv.DictReader(handle))
    print("participants", len(people), "age groups:", dict(sorted(collections.Counter(p["age_group_2023"] for p in people).items())), "gender:", dict(collections.Counter(p["gender"] for p in people)))
    label = np.asarray(Image.open(os.path.join(root, "Label", "mask_000003_R.png")).convert("L"))
    values, counts = np.unique(label, return_counts=True)
    print("soft label 000003_R: distinct values", len(values), "| share of pixels > 0:", round(float((label > 0).mean()), 3), "| share >= 128:", round(float((label >= 128).mean()), 3))

    print("== ut_fsocta")
    root = os.path.join(data, "ut_fsocta", "unpacked", "cropped", "octa")
    for part in ("macula", "disc"):
        files = os.listdir(os.path.join(root, part))
        subjects = {f.split("_")[0] for f in files}
        print(part, "images", len(files), "subjects", len(subjects), "eyes OD/OS", dict(collections.Counter(f.split("_")[1][:2] for f in files)))

    print("== soul")
    root = os.path.join(data, "soul", "unpacked", "Soul")
    images = glob.glob(os.path.join(root, "S*", "s*", "image", "*", "*.jpg"))
    unique = {os.path.basename(p) for p in images}
    print("image files", len(images), "unique file names", len(unique), "subjects (folders)", len({os.path.basename(os.path.dirname(p)) for p in images}))
    print("per subset:", {os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(p)))): 0 for p in images}.keys(), dict(collections.Counter(p.split(os.sep)[-4] for p in images)))

    print("== cardiff")
    root = os.path.join(data, "cardiff_menstrual_octa", "unpacked")
    images = glob.glob(os.path.join(root, "ISSF_*", "*", "OCTA", "raw", "*.jpg"))
    print("images", len(images), "participants", len({p.split(os.sep)[-5] for p in images}), "sessions", len({p.split(os.sep)[-4] for p in images}), "eyes:", dict(collections.Counter("R" if "_R_" in os.path.basename(p) else "L" for p in images)))

    print("== edmond")
    root = os.path.join(data, "behcet_control_edmond", "unpacked", "Control")
    for folder in sorted(os.listdir(root)):
        print("  ", folder, len(os.listdir(os.path.join(root, folder))))

    print("== kreitner vessel graph csv head")
    path = sorted(glob.glob(os.path.join(data, "kreitner_synthetic", "raw", "OCTA-seg", "datasets", "vessel_graphs", "*.csv")))[0]
    with open(path, encoding="utf-8") as handle:
        lines = [next(handle).strip() for _ in range(3)]
    print(os.path.basename(path), "rows:", sum(1 for _ in open(path, encoding="utf-8")) - 1)
    for line in lines:
        print("   ", line[:200])


if __name__ == "__main__":
    main()
