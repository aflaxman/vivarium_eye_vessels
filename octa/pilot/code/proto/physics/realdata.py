"""Readers of the real en face OCTA pictures on disk, by device, field and slab.

Every reader returns records {key, path, um (micrometres per pixel), slab}. `picture(record)`
gives the grey image as float and a mask of the pixels that are picture (no slab icon).
Downloaded files are data: they are opened with Pillow only.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

OCTA = Path(__file__).resolve().parents[3]
DATA = OCTA / "data"
RESTRICTED = OCTA / "restricted"

# Slab icon that AngioVue exports carry in the lower left corner (rows, columns of 304 x 304;
# found as the pixels that do not vary over the 39 pictures of a slab).
ROSE_ICON = (slice(266, 302), slice(3, 28))


def rose1(slab: str) -> list[dict]:
    """ROSE-1 (Optovue AngioVue 3 x 3 mm, 304 px): slab SVC, DVC or SVC_DVC. Restricted data."""
    records = []
    for part in ("train", "test"):
        folder = RESTRICTED / "rose/unpacked/ROSE/ROSE-1" / slab / part / "img"
        for path in sorted(folder.iterdir()):
            records.append({"key": f"{part}_{path.stem}", "path": path, "um": 3000.0 / 304, "slab": slab, "icon": ROSE_ICON})
    return records


def octagon(field: int, slab: str) -> list[dict]:
    """OCTAGON healthy eyes (Topcon Triton, 320 px): field 3 or 6, slab 'superf' or 'prof'."""
    root = DATA / "octagon/unpacked/OCTAGON2.0/health_labeled"
    records = []
    for path in sorted(root.glob(f"*/*/*/angio{field}{slab}.tif")):
        key = "_".join(path.parts[-4:-1]).replace(" ", "")
        records.append({"key": key, "path": path, "um": 1000.0 * field / 320, "slab": slab})
    return records


def cardiff() -> list[dict]:
    """Cardiff repeated scans of healthy women (Topcon Triton 3 x 3 mm, 320 px, superficial, JPEG)."""
    root = DATA / "cardiff_menstrual_octa/unpacked"
    return [
        {"key": path.parts[-4] + "_" + path.stem[-20:], "path": path, "um": 3000.0 / 320, "slab": "superf", "session": path.parts[-4]}
        for path in sorted(root.rglob("*.jpg"))
    ]


AROMA_KINDS = {
    "superficial": "_SuperficialAngioEnface__",
    "deep": "_DeepAngioEnfaceProjectionRemoved__",
    "retina": "_RetinaAngioEnface__",
    "superficial_structure": "_SuperficialStructuralEnface__",
    "deep_structure": "_Deep_DecorrStructuralEnface__",
    "retina_structure": "_RetinaStructuralEnface__",
}


def aroma(field: int, slab: str) -> list[dict]:
    """AROMA (Zeiss PLEX Elite 9000 through the ARI 'Macular Density' export): field 3 or 6."""
    tag, need = AROMA_KINDS[slab], f"({field}mmx{field}mm)"
    records = []
    for part in ("AROMA_train", "AROMA_test"):
        for folder in sorted(p for p in (DATA / "aroma/unpacked" / part).iterdir() if p.is_dir()):
            paths = [p for p in folder.iterdir() if tag in p.name and need in p.name]
            if paths:
                size = 300 if field == 3 else 500
                records.append({"key": folder.name, "path": paths[0], "um": 1000.0 * field / size, "slab": slab, "part": part})
    return records


def giarratano() -> list[dict]:
    """Giarratano regions (AngioVue 3 x 3 mm superficial, 91 px cut-outs) with manual vessel masks."""
    root = DATA / "giarratano_edinburgh/unpacked"
    records = []
    for path in sorted((root / "original_images").glob("*.tif"), key=lambda p: int(p.stem)):
        records.append(
            {"key": path.stem, "path": path, "um": 3000.0 / 304, "slab": "superficial", "label": root / "segmented_images" / f"{path.stem}.png"}
        )
    return records


def edmond(slab: str) -> list[dict]:
    """Control eyes of the Behcet study (AngioVue HD 6 x 6 mm by the look, 400 px): 'Superficial' or 'Deep'."""
    folder = DATA / "behcet_control_edmond/unpacked/Control" / f"{slab} PNG"
    return [
        {"key": path.stem, "path": path, "um": 6000.0 / 400, "slab": slab, "icon": (slice(350, 398), slice(2, 40))}
        for path in sorted(folder.glob("*.png"))
    ]


def picture(record: dict) -> tuple[np.ndarray, np.ndarray]:
    with Image.open(record["path"]) as image:
        grey = np.asarray(image.convert("L"), dtype=float)
    valid = np.ones(grey.shape, bool)
    if "icon" in record:
        valid[record["icon"]] = False
    return grey, valid
