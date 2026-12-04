"""What the scripts of the panel share: where things are, and how a slab on its device grid
becomes a tile.  One chain for every tile, real or simulated:

    device grid (Topcon 320 x 320, Zeiss 300 x 300, 8 bit grey)
    -> crop of CROP pixels from every side (the outermost column of real Topcon exports is
       dark, the outermost rows and columns of real Zeiss exports are bright; 8 pixels keep
       the 8 x 8 blocks of the JPEG step in place)
    -> bicubic resampling to TILE x TILE
    -> 8 bit grey PNG without compression and without metadata (every file has the same size)

Simulated Topcon slabs first pass the JPEG step that every OCTAGON file has been through
(quality 75, 4:2:0, at the device grid); Zeiss exports have no such step, so the simulated
Zeiss slabs have none either.
"""

from __future__ import annotations

import hashlib
import io
import re
from pathlib import Path

import numpy as np
from PIL import Image

WORK = Path(__file__).resolve().parents[1]
JUDGING = WORK.parent
DESIGN = JUDGING.parent
OCTA = DESIGN.parent
DATA = OCTA / "data"

CROP = 8
TILE = 608
DEVICES = {"triton_3mm": "Topcon", "plex_3mm": "Zeiss"}
NETWORKS = {
    "mesh2001": ("mesh", "2001"),
    "mesh57": ("mesh", "57"),
    "units2001": ("units", "2001"),
    "units57": ("units", "57"),
    "growth2001": ("growth", "2001"),
    "growth57": ("growth", "57"),
    "standin2001": ("standin", "2001"),
    "standin2003": ("standin", "2003"),
}
SLABS = {"superficial": "superficial", "deep": "deep_complex"}  # name in the panel -> name of the render
OCTAGON_FILES = {"superficial": "angio3superf.tif", "deep": "angio3prof.tif"}
AROMA_TAGS = {"superficial": "_SuperficialAngioEnface__", "deep": "_DeepAngioEnfaceProjectionRemoved__"}


def read_grey(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        return np.asarray(image.convert("L"), dtype=np.uint8)


def octagon_path(record: dict, slab: str) -> Path:
    eye = {"OD": "ojo derecho", "OS": "ojo izquierdo"}[record["eye"]]
    return DATA / "octagon/unpacked/OCTAGON2.0/health_labeled" / record["age_group"] / record["subject"] / eye / OCTAGON_FILES[slab]


def aroma_folder(record: dict) -> Path:
    for folder in (DATA / "aroma/unpacked" / record["part"]).iterdir():
        if folder.is_dir() and hashlib.sha256(folder.name.encode()).hexdigest()[:8] == record["id"]:
            return folder
    raise FileNotFoundError(record["id"])


def aroma_path(record: dict, slab: str) -> Path:
    paths = [p for p in aroma_folder(record).iterdir() if "(3mmx3mm)" in p.name and AROMA_TAGS[slab] in p.name]
    if len(paths) != 1:
        raise FileNotFoundError(f"{record['id']} {slab}: {len(paths)} files")
    return paths[0]


def jpeg_step(native: np.ndarray) -> np.ndarray:
    """The JPEG step of the OCTAGON files: RGB with equal channels, quality 75, 4:2:0."""
    buffer = io.BytesIO()
    Image.fromarray(np.repeat(native[..., None], 3, axis=2)).save(buffer, "JPEG", quality=75, subsampling="4:2:0")
    buffer.seek(0)
    with Image.open(buffer) as image:
        return np.asarray(image.convert("L"), dtype=np.uint8)


def tile_from_native(native: np.ndarray) -> Image.Image:
    if native.ndim != 2 or native.dtype != np.uint8 or native.shape[0] != native.shape[1]:
        raise ValueError(f"not a square 8-bit grey picture: {native.shape} {native.dtype}")
    cut = native[CROP:-CROP, CROP:-CROP]
    return Image.fromarray(np.ascontiguousarray(cut)).resize((TILE, TILE), Image.BICUBIC)


def save_tile(tile: Image.Image, path: Path) -> None:
    clean = Image.frombytes("L", tile.size, tile.tobytes())  # nothing but pixels
    clean.save(path, "PNG", compress_level=0)


Q75_LUMA = np.array(
    [8, 6, 5, 8, 12, 20, 26, 31, 6, 6, 7, 10, 13, 29, 30, 28, 7, 7, 8, 12, 20, 29, 35, 28, 7, 9, 11, 15, 26, 44, 40, 31,
     9, 11, 19, 28, 34, 55, 52, 39, 12, 18, 28, 32, 41, 52, 57, 46, 25, 32, 39, 44, 52, 61, 60, 51, 36, 46, 48, 49, 56, 50, 52, 50], float).reshape(8, 8)


def jpeg_trace(native: np.ndarray) -> float:
    """Share of the 8 x 8 DCT coefficients (steps of 3 or more) that lie within 0.2 of a
    multiple of the quality-75 step: about 0.99 after that JPEG step, 0.4 to 0.55 without."""
    from scipy.fft import dctn

    h, w = (native.shape[0] // 8) * 8, (native.shape[1] // 8) * 8
    blocks = native[:h, :w].astype(float).reshape(h // 8, 8, w // 8, 8).transpose(0, 2, 1, 3) - 128.0
    ratio = dctn(blocks, axes=(2, 3), norm="ortho") / Q75_LUMA[None, None]
    near = np.abs(ratio - np.round(ratio)) < 0.2
    return float(near[np.broadcast_to(Q75_LUMA[None, None] >= 3, near.shape)].mean())


def person_code(folder_name: str) -> str:
    return re.sub(r"(_OD|_OG|_OS|-M3|-M6)$", "", folder_name)
