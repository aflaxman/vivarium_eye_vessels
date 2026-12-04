"""Index of the real en face OCTA images on disk, by device, pattern and slab.

Every entry: device, field (mm), slab, pixel size (um), path, eye key (to pair slabs of one
scan), dataset, restricted flag. Files are data: they are opened with Pillow only.

The ROSE sets are restricted (see restricted/README.txt): numbers measured on them may be
reported, pictures of them are written under restricted/_sheets/ only.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
DATA, RESTRICTED = OCTA / "data", OCTA / "restricted"


@dataclass(frozen=True)
class Real:
    device: str  # "angiovue", "triton", "plex"
    field: float  # mm
    slab: str  # "superficial", "deep", "deep_pr", "retina", "all"
    um: float  # nominal um per pixel of the file
    path: Path
    key: str  # one scan of one eye
    dataset: str
    restricted: bool = False
    note: str = ""


def read(entry: Real | Path) -> np.ndarray:
    """The image as float32 grey levels 0..255 (colour and alpha dropped)."""
    path = entry.path if isinstance(entry, Real) else entry
    with Image.open(path) as im:
        if im.mode in ("RGBA", "LA"):
            im = im.convert("RGB")
        return np.asarray(im.convert("L"), dtype=np.float32)


def octagon() -> list[Real]:
    root = DATA / "octagon/unpacked/OCTAGON2.0/health_labeled"
    out = []
    for path in sorted(root.rglob("angio*.tif")):
        match = re.fullmatch(r"angio([36])(superf|prof)\.tif", path.name)
        if not match:
            continue
        field = float(match.group(1))
        slab = "superficial" if match.group(2) == "superf" else "deep"
        age, subject, eye = path.parts[-4], path.parts[-3], path.parts[-2]
        out.append(Real("triton", field, slab, 1000 * field / 320, path, f"{age}/{subject}/{eye}/{int(field)}", "octagon"))
    return out


def octagon_faz(entry: Real, which: str = "expert") -> Path:
    slab = "superf" if entry.slab == "superficial" else "prof"
    return entry.path.with_name(f"area{int(entry.field)}{slab}_{which}.png")


def cardiff(binary: bool = False) -> list[Real]:
    """The Cardiff exports. Some files of the set are two-valued (thresholded) pictures: they are
    left out unless binary is True (then only they are returned)."""
    root = DATA / "cardiff_menstrual_octa/unpacked"
    out = []
    for path in sorted(root.rglob("*.jpg")):
        a = read(path)
        two_valued = float(((a < 40) | (a > 215)).mean()) > 0.9
        if two_valued == binary:
            out.append(Real("triton", 3.0, "superficial", 1000 * 3 / 320, path, path.stem, "cardiff"))
    return out


def coips() -> list[Real]:
    root = DATA / "coips_quality/unpacked/quality_assessment/3x3"
    out = []
    for path in sorted(root.rglob("*.png")):
        out.append(Real("triton", 3.0, "superficial", 0.0, path, path.stem, "coips", note=f"{path.parts[-3]}/{path.parts[-2]}"))
    return out


def aroma(split: str = "both") -> list[Real]:
    out = []
    names = {
        "SuperficialAngioEnface__": "superficial",
        "DeepAngioEnfaceProjectionRemoved__": "deep_pr",
        "RetinaAngioEnface__": "retina",
    }
    for part in ("AROMA_train", "AROMA_test"):
        if split not in ("both", part):
            continue
        for folder in sorted((DATA / "aroma/unpacked" / part).iterdir()):
            if not folder.is_dir():
                continue
            for path in sorted(folder.glob("*.png")):
                for tag, slab in names.items():
                    # the en face image itself: "..._sn0000_<tag>__<code>.png"; overlays continue with
                    # "_20...", maps and traces have two underscores before the tag
                    if re.search(r"_sn\d+_" + tag, path.name):
                        field = 3.0 if "(3mmx3mm)" in path.name else 6.0 if "(6mmx6mm)" in path.name else 0.0
                        if field:
                            pixels = 300 if field == 3.0 else 500
                            out.append(Real("plex", field, slab, 1000 * field / pixels, path, f"{part}/{folder.name}", "aroma"))
    return out


def aroma_file(entry: Real, tag: str) -> Path | None:
    """Another file of the same scan, e.g. tag '__FAZ_20Area_20Map__' or '_SuperficialStructuralEnface__'."""
    found = [p for p in entry.path.parent.glob("*.png") if tag in p.name]
    return found[0] if found else None


def giarratano() -> list[Real]:
    root = DATA / "giarratano_edinburgh/unpacked/original_images"
    return [
        Real("angiovue", 3.0, "superficial", 1000 * 3 / 304, path, path.stem, "giarratano", note="91 px region")
        for path in sorted(root.glob("*.tif"), key=lambda p: int(p.stem))
    ]


def ut_fsocta() -> list[Real]:
    root = DATA / "ut_fsocta/unpacked/cropped/octa/macula"
    out = []
    for path in sorted(root.glob("*.png")):
        with Image.open(path) as im:
            width = im.size[0]
        field = 3.0 if width == 304 else 6.0
        out.append(Real("angiovue", field, "superficial", 1000 * field / width, path, path.stem, "ut_fsocta", note="icon in the lower left corner"))
    return out


def edmond() -> list[Real]:
    out = []
    for folder, slab in (("Superficial PNG", "superficial"), ("Deep PNG", "deep")):
        for path in sorted((DATA / "behcet_control_edmond/unpacked/Control" / folder).glob("*.png")):
            out.append(Real("angiovue", 6.0, slab, 15.0, path, path.stem, "edmond", note="400 px; icon in the lower left corner"))
    return out


def rose1() -> list[Real]:
    root = RESTRICTED / "rose/unpacked/ROSE/ROSE-1"
    out = []
    for folder, slab in (("SVC", "superficial"), ("DVC", "deep_pr"), ("SVC_DVC", "all")):
        for split in ("train", "test"):
            for path in sorted((root / folder / split / "img").glob("*")):
                out.append(Real("angiovue", 3.0, slab, 1000 * 3 / 304, path, f"{split}/{path.stem}", "rose1", restricted=True))
    return out


def rose_o_faz(entry: Real) -> Path:
    split, stem = entry.key.split("/")
    return RESTRICTED / "rose_o/unpacked/ROSE-O" / split / "gt/FAZ" / f"{stem}.png"


def everything() -> list[Real]:
    return octagon() + cardiff() + coips() + aroma() + giarratano() + ut_fsocta() + edmond() + rose1()


if __name__ == "__main__":
    from collections import Counter

    count = Counter((e.dataset, e.device, e.field, e.slab) for e in everything())
    for key in sorted(count):
        print(key, count[key])


def _read_xlsx(path: Path) -> list[dict[str, str | None]]:
    """First sheet of an .xlsx as rows {column letter: text}. The file is data: no macros, no DOCTYPE."""
    import xml.etree.ElementTree as ET
    import zipfile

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
            cells: dict[str, str | None] = {}
            for cell in row.findall(f"{ns}c"):
                column = re.match(r"[A-Z]+", cell.get("r", "")).group(0)
                value = cell.find(f"{ns}v")
                if value is None:
                    cells[column] = None
                elif cell.get("t") == "s":
                    cells[column] = strings[int(value.text)]
                else:
                    cells[column] = value.text
            rows.append(cells)
        return rows


AROMA_GRADES = {
    "B": "motion_blink",
    "C": "tilt",
    "D": "defocus",
    "E": "decentration_z_offset",
    "F": "shadow_masking",
    "G": "faz_segmentation",
    "H": "refractive_shift",
    "I": "projection",
}


def aroma_grades() -> dict[str, dict]:
    """Per scan key ('AROMA_train/<folder>'): the graders' artifact grades 0-3, signal power, quality."""
    out: dict[str, dict] = {}
    for part, name in (("AROMA_train", "artefacts_labels.xlsx"), ("AROMA_test", "artefacts_labels_testing_set.xlsx")):
        for row in _read_xlsx(DATA / "aroma/unpacked" / name)[1:]:
            folder = row.get("A")
            if not folder or not (DATA / "aroma/unpacked" / part / folder).is_dir():
                continue
            grades = {label: int(float(row[column])) if row.get(column) not in (None, "") else 0 for column, label in AROMA_GRADES.items()}
            signal = row.get("J")
            grades["signal_power"] = float(signal) if signal not in (None, "") else None
            grades["quality"] = row.get("N")
            out[f"{part}/{folder}"] = grades
    return out
