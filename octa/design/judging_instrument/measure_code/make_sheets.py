"""Comparison sheets: real exports beside the renderings of both prototypes.

    python -I make_sheets.py [compare] [crops] [regions] [lumen]

Any sheet that shows a ROSE-1 picture (the real AngioVue 3 mm exports) is written to the restricted
folder and nowhere else. No UT-FSOCTA picture is read. Captions carry no subject codes.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import realdata as rd
from sheet_tool import read_grey, sheet

WORK = HERE.parent / "work"
OPEN = HERE.parent / "sheets"
RESTRICTED = rd.OCTA / "restricted/_sheets/judging_instrument"
REAL_SLAB = {"angiovue_6mm_hd": {"deep": "deep_raw"}}
EXPORT_SLAB = {"plex_3mm": {"retina": "all"}, "plex_6mm": {"retina": "all"}, "angiovue_6mm_hd": {"deep": "deep_raw"}}
PHYSICS_SLAB = {"plex_6mm": {"retina": "all"}, "angiovue_6mm_hd": {"deep": "deep_raw"}}
DEVICE_SLABS = {
    "angiovue_3mm": ("superficial", "deep", "all"),
    "angiovue_6mm_hd": ("superficial", "deep"),
    "triton_3mm": ("superficial", "deep"),
    "triton_6mm": ("superficial", "deep"),
    "plex_3mm": ("superficial", "deep", "retina"),
    "plex_6mm": ("superficial", "deep", "retina"),
}


def rendered(proto: str, device: str, net: str, slab: str, seed: int = 1, tag: str = "nominal", variant: str = "asis") -> np.ndarray | None:
    table = EXPORT_SLAB if proto == "export" else PHYSICS_SLAB
    name = table.get(device, {}).get(slab, slab)
    path = WORK / "renders" / tag / proto / device / f"{net}__{variant}__s{seed}__{name}.png"
    return read_grey(path) if path.exists() else None


def real_pictures(device: str, slab: str, count: int) -> list[np.ndarray]:
    items = rd.scans(device, quality=("Good",)) if device.startswith("plex") else rd.scans(device)
    name = REAL_SLAB.get(device, {}).get(slab, slab)
    chosen = [item for item in items if name in item["slabs"]]
    step = max(1, len(chosen) // count)
    return [rd.read_grey(item["slabs"][name]) for item in chosen[::step][:count]]


def out_dir(device: str) -> Path:
    return RESTRICTED if device in rd.RESTRICTED else OPEN


def compare() -> None:
    for device, slabs in DEVICE_SLABS.items():
        field = "3" if "3mm" in device else "6"
        nets = [f"{design}_2001_{field}" for design in ("standin", "mesh", "units", "growth")]
        for slab in slabs:
            real = real_pictures(device, slab, 3)
            tiles = [(f"real {i + 1}", img) for i, img in enumerate(real)] + [("", np.zeros_like(real[0]))]
            for proto in ("physics", "export"):
                for net in nets:
                    img = rendered(proto, device, net, slab)
                    tiles.append((f"{proto}: {net}", img if img is not None else np.zeros_like(real[0])))
            where = out_dir(device)
            sheet(tiles, 4, where / f"compare_{device}_{slab}.png", scale=2 if field == "3" else 1, title=f"{device}, {slab}: real exports (top), thin-volume prototype (middle), export prototype (bottom); nominal acquisition, seed 1")
            if device in rd.RESTRICTED:  # the renderings alone may be shown openly
                sheet(tiles[4:], 4, OPEN / f"rendered_{device}_{slab}.png", scale=2, title=f"{device}, {slab}: thin-volume prototype (top), export prototype (bottom); the real pictures of this device are restricted")


def crops() -> None:
    """One square millimetre at four times the size: texture of vessels and background."""
    for device, slabs in DEVICE_SLABS.items():
        field = "3" if "3mm" in device else "6"
        um = rd.UM[device]
        side = int(round(1000.0 / um))
        for slab in slabs[:2]:
            real = real_pictures(device, slab, 2)

            def cut(img: np.ndarray) -> np.ndarray:
                n = img.shape[0]
                r0, c0 = int(0.52 * n), int(0.56 * n)  # below and beside the fovea: capillaries and a few wide vessels
                r0, c0 = min(r0, n - side), min(c0, n - side)
                return img[r0 : r0 + side, c0 : c0 + side]

            tiles = [(f"real {i + 1}", cut(img)) for i, img in enumerate(real)]
            for proto in ("physics", "export"):
                for design in ("mesh", "units", "growth"):
                    img = rendered(proto, device, f"{design}_2001_{field}", slab)
                    if img is not None:
                        tiles.append((f"{proto}: {design}", cut(img)))
            scale = max(1, int(round(4 * 100 / side)))
            where = out_dir(device)
            sheet(tiles, 4, where / f"crops_{device}_{slab}.png", scale=scale, title=f"{device}, {slab}: 1 mm x 1 mm, real and rendered")


def regions() -> None:
    """Cut-outs of 91 x 91 px of AngioVue 3 mm superficial slabs: the open set of Giarratano et al.
    beside the same cut-outs of the renderings (no restricted picture)."""
    folder = rd.DATA / "giarratano_edinburgh/unpacked/original_images"
    tiles = [(f"real region {n}", read_grey(folder / f"{n}.tif")) for n in (1, 2, 7, 12, 23, 31, 40, 52)]
    for proto in ("physics", "export"):
        for design in ("standin", "mesh", "units", "growth"):
            img = rendered(proto, "angiovue_3mm", f"{design}_2001_3", "superficial")
            if img is None:
                continue
            c = img.shape[0] // 2
            tiles.append((f"{proto}: {design}, fovea", img[c - 45 : c + 46, c - 45 : c + 46]))
            tiles.append((f"{proto}: {design}, beside", img[c - 45 : c + 46, c + 45 : c + 136]))
    sheet(tiles, 8, OPEN / "regions_angiovue_3mm_superficial.png", scale=3, title="AngioVue 3 mm superficial, cut-outs of 91 x 91 px: Giarratano et al. (top) and both prototypes")


def lumen() -> None:
    variants = ("asis", "x1.2", "x1.35", "x1.5", "d5", "d6", "d7", "d8")
    for design in ("mesh", "units", "growth"):
        net = f"{design}_2001_3"
        tiles = []
        for proto, prefix in (("physics", "sat+"), ("physics", ""), ("export", "")):
            for variant in variants:
                name = "sat" if (prefix and variant == "asis") else prefix + variant
                tag = "nominal" if name == "asis" else "dark"
                img = rendered(proto, "angiovue_3mm", net, "superficial", tag=tag, variant=name)
                label = f"{proto} {'saturated flow ' if prefix else ''}{variant}"
                tiles.append((label, img if img is not None else np.zeros((304, 304))))
        sheet(tiles, 8, OPEN / f"lumen_series_angiovue_3mm_{design}.png", scale=1, title=f"{net}, AngioVue 3 mm superficial: capillary lumens as built, times 1.2, 1.35, 1.5, and all at 5, 6, 7, 8 um. Rows: thin-volume with every lumen saturated; thin-volume with the network's speeds (where rendered); export")


if __name__ == "__main__":
    todo = sys.argv[1:] or ["compare", "crops", "regions", "lumen"]
    for name in todo:
        {"compare": compare, "crops": crops, "regions": regions, "lumen": lumen}[name]()
