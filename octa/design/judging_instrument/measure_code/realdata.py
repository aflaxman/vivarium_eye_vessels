"""Index of the real exported pictures on disk, by device, field and slab (my own; read only).

    scans("angiovue_3mm") -> list of {"key", "slabs": {slab: path}, "um", "pixels"}

Slab names are those of the renderings: superficial, deep (deeper complex as the device exports it
by default), deep_raw (deep without removal of projections), all (both complexes), retina.

    angiovue_3mm      ROSE-1 (restricted): SVC, DVC, SVC+DVC of 39 subjects, 304 px, 9.87 um
    angiovue_regions  Giarratano: 55 regions of 91 x 91 px of the superficial slab, 9.87 um, with labels
    angiovue_6mm_hd   control eyes of the Behcet study on Edmond: superficial (80) and deep without
                      removal (79), 400 px, 15 um; the device is not named by the record
    triton_3mm/_6mm   OCTAGON, healthy: superficial and deep of 36 eyes, 320 px, 9.375 and 18.75 um
    plex_3mm/_6mm     AROMA: superficial, deep (projections removed), whole retina; 300 px at 10 um
                      (137 scans), 500 px at 12 um (144 scans); quality grades per scan
    triton_3mm_cardiff  Cardiff: superficial, 99 pictures of another Triton software, 320 px
"""
from __future__ import annotations

import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree

import numpy as np
from PIL import Image

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
DATA = OCTA / "data"
ROSE1 = OCTA / "restricted/rose/unpacked/ROSE/ROSE-1"
RESTRICTED = {"angiovue_3mm"}  # sets whose pictures may be shown only in the restricted sheets folder
NEVER_SHOWN = {"ut_fsocta"}

UM = {"angiovue_3mm": 3000.0 / 304, "angiovue_regions": 3000.0 / 304, "angiovue_6mm_hd": 15.0, "triton_3mm": 3000.0 / 320, "triton_6mm": 6000.0 / 320, "plex_3mm": 10.0, "plex_6mm": 12.0, "triton_3mm_cardiff": 3000.0 / 320}


def read_grey(path: Path) -> np.ndarray:
    im = Image.open(path)
    if im.mode != "L":
        im = im.convert("RGB").convert("L")
    return np.asarray(im).astype(np.float32)


def valid_mask(device: str, shape: tuple[int, int]) -> np.ndarray:
    """Pixels that belong to the picture. AngioVue exports carry a slab icon at the lower left
    (ROSE-1: rows 273-296, columns 7-21 of 304; the Edmond pictures: rows 365-396, columns 10-29 of
    400); it is taken out with a margin, in real pictures and in the renderings compared with them."""
    valid = np.ones(shape, dtype=bool)
    if device == "angiovue_3mm" and shape[0] == 304:
        valid[269:301, 3:26] = False
    if device == "angiovue_6mm_hd" and shape[0] == 400:
        valid[358:400, 4:36] = False
    return valid


def _xlsx_rows(path: Path) -> list[dict]:
    """Rows of the first sheet of an xlsx file as {column letter: value} (no spreadsheet library)."""
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(path) as z:
        strings = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ElementTree.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns):
                strings.append("".join(t.text or "" for t in si.iter("{%s}t" % ns["m"])))
        sheet = ElementTree.fromstring(z.read("xl/worksheets/sheet1.xml"))
    rows = []
    for row in sheet.iter("{%s}row" % ns["m"]):
        values = {}
        for c in row.findall("m:c", ns):
            v = c.find("m:v", ns)
            if v is None or v.text is None:
                continue
            column = re.match(r"[A-Z]+", c.get("r")).group(0)
            values[column] = strings[int(v.text)] if c.get("t") == "s" else v.text
        rows.append(values)
    return rows


def aroma_grades() -> dict:
    """Folder name -> {"quality": Good | Sufficient | Poor, "motion": grade of motion or blink, ...}."""
    out = {}
    for name in ("artefacts_labels.xlsx", "artefacts_labels_testing_set.xlsx"):
        rows = _xlsx_rows(DATA / "aroma/unpacked" / name)
        header = {v: k for k, v in rows[0].items()}
        key_col, quality_col, motion_col = header.get("ID ARI-Network", "A"), header.get("Global quality"), header.get("Motion / blink")
        for row in rows[1:]:
            if key_col in row and quality_col in row and row[quality_col] in ("Good", "Sufficient", "Poor"):
                out[row[key_col].strip()] = {"quality": row[quality_col], "motion": row.get(motion_col)}
    return out


def scans(device: str, quality: tuple[str, ...] | None = None) -> list[dict]:
    um = UM[device]
    out = []
    if device == "angiovue_3mm":
        for part in ("train", "test"):
            for path in sorted((ROSE1 / "SVC" / part / "img").glob("*.tif")):
                n = path.stem
                out.append({"key": f"{part}_{n}", "slabs": {"superficial": path, "deep": ROSE1 / "DVC" / part / "img" / f"{n}.tif", "all": ROSE1 / "SVC_DVC" / part / "img" / f"{n}.png"}})
    elif device == "angiovue_regions":
        folder = DATA / "giarratano_edinburgh/unpacked"
        for path in sorted((folder / "original_images").glob("*.tif"), key=lambda p: int(p.stem)):
            out.append({"key": path.stem, "slabs": {"superficial": path}, "label": folder / "segmented_images" / f"{path.stem}.png"})
    elif device == "angiovue_6mm_hd":
        folder = DATA / "behcet_control_edmond/unpacked/Control"
        for path in sorted((folder / "Superficial PNG").glob("*.png")):
            slabs = {"superficial": path}
            deep = folder / "Deep PNG" / path.name
            if deep.exists():
                slabs["deep_raw"] = deep
            out.append({"key": path.stem, "slabs": slabs})
    elif device in ("triton_3mm", "triton_6mm"):
        field = "3" if device == "triton_3mm" else "6"
        root = DATA / "octagon/unpacked/OCTAGON2.0/health_labeled"
        for sup in sorted(root.glob(f"*/*/*/angio{field}superf.tif")):
            eye = sup.parent
            slabs = {"superficial": sup}
            if (eye / f"angio{field}prof.tif").exists():
                slabs["deep"] = eye / f"angio{field}prof.tif"
            key = f"{eye.parent.parent.name}_{eye.parent.name}_{'L' if 'izquierdo' in eye.name else 'R'}"
            out.append({"key": key, "slabs": slabs, "zone_labels": {s: [eye / f"area{field}{t}_{who}.png" for who in ("expert", "manual")] for s, t in (("superficial", "superf"), ("deep", "prof"))}})
    elif device in ("plex_3mm", "plex_6mm"):
        tag = "(3mmx3mm)" if device == "plex_3mm" else "(6mmx6mm)"
        grades = aroma_grades()
        for part in ("AROMA_train", "AROMA_test"):
            for folder in sorted((DATA / "aroma/unpacked" / part).iterdir()):
                if not folder.is_dir():
                    continue
                files = [f for f in folder.iterdir() if tag in f.name]
                if not files:
                    continue
                slabs = {}
                for slab, mark in (("superficial", "sn0000_SuperficialAngioEnface__"), ("deep", "sn0000_DeepAngioEnfaceProjectionRemoved__"), ("retina", "sn0000_RetinaAngioEnface__")):
                    match = [f for f in files if mark in f.name and "Overlay" not in f.name]
                    if match:
                        slabs[slab] = match[0]
                if "superficial" not in slabs:
                    continue
                grade = grades.get(folder.name.strip(), {})
                if quality is not None and grade.get("quality") not in quality:
                    continue
                out.append({"key": f"{part[6:]}_{folder.name}", "slabs": slabs, "quality": grade.get("quality"), "motion_grade": grade.get("motion")})
    elif device == "triton_3mm_cardiff":
        for path in sorted((DATA / "cardiff_menstrual_octa/unpacked").rglob("*.jpg")):
            out.append({"key": path.stem, "slabs": {"superficial": path}})
    else:
        raise ValueError(device)
    for item in out:
        item["um"] = um
        item["device"] = device
    return out


if __name__ == "__main__":
    for device in UM:
        found = scans(device)
        slabs = sorted({s for item in found for s in item["slabs"]})
        shapes = sorted({read_grey(item["slabs"]["superficial"]).shape for item in found[:5]})
        line = f"{device:20s} scans {len(found):4d}  slabs {slabs}  first shapes {shapes}  um {UM[device]:.3f}"
        if device.startswith("plex"):
            from collections import Counter

            line += f"  quality {dict(Counter(item['quality'] for item in found))}"
        print(line)
