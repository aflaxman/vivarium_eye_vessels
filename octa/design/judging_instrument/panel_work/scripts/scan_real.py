"""Facts about the real 3 mm exports that the panel may use (read only; run with python -I -B).

    python -I -B scan_real.py OUT.json

OCTAGON: every angio3superf.tif / angio3prof.tif of the healthy eyes. AROMA: every 3 mm scan with its
quality grade. Per file: container format, size, mode, JPEG tables, grey statistics, outer lines.
"""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

DATA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/data")


def facts(path: Path) -> dict:
    with Image.open(path) as im:
        fmt, mode, size = im.format, im.mode, im.size
        info = {k: (v if isinstance(v, (int, float, str)) else str(v)[:60]) for k, v in im.info.items() if k in ("dpi", "compression", "jfif", "jfif_version", "progressive")}
        quant = None
        if fmt == "JPEG":
            quant = {str(k): list(v)[:8] for k, v in im.quantization.items()}
        a = np.asarray(im.convert("RGB") if im.mode not in ("L", "RGB") else im)
    grey_equal = bool(a.ndim == 2 or (np.array_equal(a[..., 0], a[..., 1]) and np.array_equal(a[..., 1], a[..., 2])))
    g = a if a.ndim == 2 else a[..., :3].astype(np.float32).mean(axis=2)
    g = g.astype(np.float32)
    h, w = g.shape
    inner = g[4:-4, 4:-4]
    rows = g.mean(axis=1)
    return {
        "format": fmt, "mode": mode, "size": list(size), "bytes": path.stat().st_size, "info": info, "quant": quant,
        "channels_equal": grey_equal, "dtype": str(a.dtype),
        "mean": float(g.mean()), "sd": float(g.std()), "min": float(g.min()), "max": float(g.max()),
        "p01": float(np.percentile(g, 1)), "p50": float(np.percentile(g, 50)), "p99": float(np.percentile(g, 99)),
        "share_0": float((g <= 0).mean()), "share_255": float((g >= 255).mean()),
        "levels": int(len(np.unique(np.round(g)))),
        "edge_rows": [float(g[0].mean()), float(g[1].mean()), float(g[-2].mean()), float(g[-1].mean())],
        "edge_cols": [float(g[:, 0].mean()), float(g[:, 1].mean()), float(g[:, -2].mean()), float(g[:, -1].mean())],
        "inner_mean": float(inner.mean()),
        "row_step_max": float(np.abs(np.diff(rows)).max()), "row_min": float(rows.min()), "row_max": float(rows.max()),
        "col_step_max": float(np.abs(np.diff(g.mean(axis=0))).max()),
    }


def read_xlsx(path: Path) -> list[dict]:
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    with zipfile.ZipFile(path) as archive:
        def xml(name: str) -> ET.Element:
            raw = archive.read(name)
            if b"<!DOCTYPE" in raw or b"<!ENTITY" in raw:
                raise ValueError("refusing a spreadsheet part with a DOCTYPE")
            return ET.fromstring(raw)
        strings = []
        if "xl/sharedStrings.xml" in archive.namelist():
            for item in xml("xl/sharedStrings.xml").findall(f"{ns}si"):
                strings.append("".join(t.text or "" for t in item.iter(f"{ns}t")))
        rows = []
        for row in xml("xl/worksheets/sheet1.xml").iter(f"{ns}row"):
            cells = {}
            for cell in row.findall(f"{ns}c"):
                column = re.match(r"[A-Z]+", cell.get("r", "")).group(0)
                value = cell.find(f"{ns}v")
                cells[column] = None if value is None else (strings[int(value.text)] if cell.get("t") == "s" else value.text)
            rows.append(cells)
        return rows


def main() -> None:
    out = {"octagon": [], "aroma": [], "aroma_header": {}}
    root = DATA / "octagon/unpacked/OCTAGON2.0/health_labeled"
    for path in sorted(root.rglob("angio3*.tif")):
        if path.name not in ("angio3superf.tif", "angio3prof.tif"):
            continue
        age, subject, eye = path.parts[-4], path.parts[-3], path.parts[-2]
        out["octagon"].append({"age": age, "subject": subject, "eye": eye, "slab": "superficial" if "superf" in path.name else "deep", "path": str(path), **facts(path)})
    grades = {}
    for part, name in (("AROMA_train", "artefacts_labels.xlsx"), ("AROMA_test", "artefacts_labels_testing_set.xlsx")):
        rows = read_xlsx(DATA / "aroma/unpacked" / name)
        out["aroma_header"][part] = rows[0]
        for row in rows[1:]:
            if row.get("A"):
                grades[(part, row["A"])] = row
    for part in ("AROMA_train", "AROMA_test"):
        for folder in sorted((DATA / "aroma/unpacked" / part).iterdir()):
            if not folder.is_dir():
                continue
            files = sorted(folder.glob("*.png"))
            if not files or "(3mmx3mm)" not in files[0].name:
                continue
            sup = [p for p in files if re.search(r"_sn\d+_SuperficialAngioEnface__", p.name)]
            deep = [p for p in files if re.search(r"_sn\d+_DeepAngioEnfaceProjectionRemoved__", p.name)]
            entry = {"part": part, "folder": folder.name, "n_sup": len(sup), "n_deep": len(deep), "grades": grades.get((part, folder.name)),
                     "eye_in_name": ("OD" if "_OD_" in files[0].name else "OS" if "_OS_" in files[0].name else "?")}
            if len(sup) == 1 and len(deep) == 1:
                entry["superficial"] = {"path": str(sup[0]), **facts(sup[0])}
                entry["deep"] = {"path": str(deep[0]), **facts(deep[0])}
            out["aroma"].append(entry)
    Path(sys.argv[1]).write_text(json.dumps(out, indent=1))
    print(len(out["octagon"]), "octagon files;", len(out["aroma"]), "aroma 3 mm scans")


if __name__ == "__main__":
    main()
