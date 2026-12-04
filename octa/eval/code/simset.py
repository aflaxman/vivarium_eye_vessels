"""The folder layout of a simulated training set, and its reader.

    SET/
      meta.json
      images/<id>.png                 one en face image per sample, 8- or 16-bit grey
      labels/all/<id>.png             every visible vessel, as pixels
      labels/large/<id>.png           large vessels only, as strokes
      labels/thick/<id>.png           ROSE-1 style: the wider vessels as pixels
      labels/thin/<id>.png            ROSE-1 style: centre lines, one pixel wide, of every
                                      labelled vessel (wide ones included)

Labels are PNG files of the size of their image; a pixel > 127 is vessel. <id> is any file stem;
the same stems must be present under images/ and under every label folder that exists. A set
needs only the label folders of the tests it is to be used for:

    test set        label policy   training target                       slab of the test images
    giarratano      all            labels/all                            svc (ILM-IPL)
    octa500_3m      large          labels/large                          inner_retina (ILM-OPL)
    rose1_svc       thick_thin     labels/thick OR labels/thin (union)   svc
    rose1_svc_dvc   thick_thin     the same                              inner_retina
    rose1_dvc       thin           labels/thin grown by one pixel;       dvc
                                   scored on centre lines

meta.json (required keys marked *):
    "layout"*        "octa-simset-1"
    "name"*          short name; it appears in file names and tables
    "pixel_size_um"* micrometres per pixel of images and labels (one number; square pixels)
    "device"*        the instrument whose images the set imitates: one of DEVICES, or "generic"
    "slab"*          "svc", "dvc" or "inner_retina": what the images show
    "labels"*        {policy folder: one sentence on how the label was made}
    "role"           "simulator" (the default when the key is absent) or "null": a set that holds
                     no anatomy and is kept as the floor of the tests (make_null_set.py). The role
                     goes into the run records, and the tables name the rows of a null set NULL SET.
    "field_mm", "source", "seed", ... free

How pixel size and device are used: a set is trained on as it is when its pixel size is within 5 %
of the test set's; otherwise images and mask labels are resampled to the test set's pixel size
(area averaging; masks thresholded at half cover; centre lines are thinned again). Device and slab
are compared with the test set's and a difference is written into the result as a warning, not
refused, because a network trained on the wrong slab is itself a test.

The first 90 % of the sorted identifiers are the training part, the last 10 % the validation part
on which the probability threshold is chosen.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

sys.path.insert(0, str(Path(__file__).resolve().parent))
from datasets import Info, Sample  # noqa: E402

LAYOUT = "octa-simset-1"
DEVICES = ("optovue_rtvue_xr", "zeiss_plex_elite", "zeiss_cirrus", "topcon_triton", "heidelberg_spectralis", "generic")
SLABS = ("svc", "dvc", "inner_retina")
ROLES = ("simulator", "null")
POLICY_FOLDERS = {"all": ["all"], "large": ["large"], "thick_thin": ["thick", "thin"], "thin": ["thin"], "thick": ["thick"]}
REQUIRED = ("layout", "name", "pixel_size_um", "device", "slab", "labels")
MIN_SIDE = 96  # px; the largest training window of the tests (88 px for Giarratano, 96 px for the others)


class LayoutError(ValueError):
    pass


def read_meta(folder: Path) -> dict:
    path = folder / "meta.json"
    if not path.is_file():
        raise LayoutError(f"{folder}: no meta.json")
    meta = json.loads(path.read_text())
    missing = [k for k in REQUIRED if k not in meta]
    if missing:
        raise LayoutError(f"{path}: missing keys {missing}")
    if meta["layout"] != LAYOUT:
        raise LayoutError(f"{path}: layout is {meta['layout']!r}, expected {LAYOUT!r}")
    if not isinstance(meta["pixel_size_um"], (int, float)) or not 0.5 < float(meta["pixel_size_um"]) < 100:
        raise LayoutError(f"{path}: pixel_size_um must be a number of micrometres per pixel")
    if meta["device"] not in DEVICES:
        raise LayoutError(f"{path}: device {meta['device']!r} is not one of {DEVICES}")
    if meta["slab"] not in SLABS:
        raise LayoutError(f"{path}: slab {meta['slab']!r} is not one of {SLABS}")
    if meta.get("role", "simulator") not in ROLES:
        raise LayoutError(f"{path}: role {meta['role']!r} is not one of {ROLES}")
    return meta


def identifiers(folder: Path) -> list[str]:
    ids = sorted(p.stem for p in (folder / "images").glob("*.png"))
    if not ids:
        raise LayoutError(f"{folder}/images holds no PNG file")
    return ids


def check(folder: Path, policies: list[str] | None = None) -> dict:
    """Validate a set; returns {"meta", "ids", "policies", "min_side"} or raises LayoutError naming the fault.

    Refused: a missing or faulty meta.json, no label for an image, fewer than two images, an image under
    MIN_SIDE pixels, a label of another size than its image (every image is compared), and a first label
    whose largest value lies between 1 and 127 (written as 0 and 1 instead of 0 and 255).
    """
    folder = Path(folder)
    meta = read_meta(folder)
    ids = identifiers(folder)
    present = [p for p, subs in POLICY_FOLDERS.items() if all((folder / "labels" / s).is_dir() for s in subs)]
    for policy in policies or []:
        if policy not in present:
            raise LayoutError(f"{folder}: label folders {POLICY_FOLDERS[policy]} for policy {policy!r} are missing")
    for policy in present:
        for sub in POLICY_FOLDERS[policy]:
            have = {p.stem for p in (folder / "labels" / sub).glob("*.png")}
            lacking = [i for i in ids if i not in have]
            if lacking:
                raise LayoutError(f"{folder}/labels/{sub}: no label for {len(lacking)} images, e.g. {lacking[:3]}")
            if sub not in meta["labels"]:
                raise LayoutError(f"{folder}/meta.json: 'labels' does not describe {sub!r}")
    if len(ids) < 2:
        raise LayoutError(f"{folder}/images holds {len(ids)} image; at least 2 are needed (the last tenth, at least one, gives the threshold)")
    subs = sorted({s for policy in present for s in POLICY_FOLDERS[policy]})
    min_side = None
    for i in ids:  # sizes are read from the file headers; every image, not only the first
        size = Image.open(folder / "images" / f"{i}.png").size
        if min(size) < MIN_SIDE:
            raise LayoutError(f"{folder}: image {i} is {size}; images must be at least {MIN_SIDE} px on a side")
        min_side = min(size) if min_side is None else min(min_side, min(size))
        for sub in subs:
            lab = Image.open(folder / "labels" / sub / f"{i}.png")
            if lab.size != size:
                raise LayoutError(f"{folder}: label {sub}/{i} is {lab.size}, its image {size}")
    for sub in subs:  # a label written with the values 0 and 1 would be read as empty (vessel is above 127)
        lab = Image.open(folder / "labels" / sub / f"{ids[0]}.png")
        if lab.mode != "1":
            top = int(np.asarray(lab if lab.mode == "L" else lab.convert("L")).max())
            if 0 < top <= 127:
                raise LayoutError(f"{folder}: label {sub}/{ids[0]} has no value above 127 (largest {top}); vessel pixels must be written as 255")
    return {"meta": meta, "ids": ids, "policies": present, "min_side": min_side}


def fingerprint(folder: Path, policy: str) -> str:
    """What a run on this set reads for one label policy, as one md5 sum.

    It covers the entries of meta.json that enter a run (pixel size, device, slab, role) and the name and
    the bytes of every image and of every label file of the policy's folders. A set that is rendered again,
    relabelled or given other images has another fingerprint; a folder that is moved or copied keeps it.
    experiments.simulated() writes it into the run record ("sim_fingerprint") and refuses a tag whose
    records were made from another set. Read from the files at every call (a fraction of a second).
    """
    folder = Path(folder)
    meta = read_meta(folder)
    h = hashlib.md5(json.dumps([meta["pixel_size_um"], meta["device"], meta["slab"], meta.get("role", "simulator")]).encode())
    for sub in ["images"] + [f"labels/{s}" for s in POLICY_FOLDERS[policy]]:
        for p in sorted((folder / sub).glob("*.png")):
            h.update(f"{sub}/{p.name}".encode())
            h.update(p.read_bytes())
    return h.hexdigest()


def _grey(path: Path) -> np.ndarray:
    im = Image.open(path)
    if im.mode == "I;16":
        return np.asarray(im).astype(np.float32) / 65535.0
    if im.mode != "L":
        im = im.convert("L")
    return np.asarray(im).astype(np.float32) / 255.0


def _mask(path: Path) -> np.ndarray:
    im = Image.open(path)
    a = np.asarray(im if im.mode in ("L", "1") else im.convert("L"))
    # a one-bit PNG arrives as a bool array whose bytes are 0 and 255; `!= 0` makes clean booleans
    # (astype(bool) kept the 255, on which skimage's skeletonize crashes)
    return a != 0 if a.dtype == bool else a > 127


def _resize(a: np.ndarray, factor: float) -> np.ndarray:
    h, w = a.shape
    size = (max(1, int(round(w * factor))), max(1, int(round(h * factor))))
    return np.asarray(Image.fromarray(a.astype(np.float32), mode="F").resize(size, Image.BOX if factor < 1 else Image.BILINEAR))


def load(folder: Path, info: Info, part: str, limit: int = 0) -> tuple[list[Sample], list[str]]:
    """Samples of a simulated set with the training target of test set `info`, and warnings."""
    folder = Path(folder)
    got = check(folder, [info.policy])
    meta, ids = got["meta"], got["ids"]
    n_val = max(1, len(ids) // 10)
    ids = ids[:-n_val] if part == "train" else ids[-n_val:]
    if limit:
        ids = ids[:limit]
    warnings = []
    factor = float(meta["pixel_size_um"]) / info.pixel_size_um
    resample = abs(factor - 1.0) > 0.05
    if resample:
        warnings.append(f"pixel size {meta['pixel_size_um']:.2f} um resampled to {info.pixel_size_um:.2f} um")
    if meta["device"] != info.device:
        warnings.append(f"device of the set is {meta['device']}, of the test set {info.device}")
    if meta["slab"] != info.slab:
        warnings.append(f"slab of the set is {meta['slab']}, of the test set {info.slab}")
    out = []
    for i in ids:
        image = _grey(folder / "images" / f"{i}.png")
        centre = None
        if info.policy == "thick_thin":
            thick = _mask(folder / "labels" / "thick" / f"{i}.png")
            centre = _mask(folder / "labels" / "thin" / f"{i}.png")
        elif info.policy == "thin":
            centre = _mask(folder / "labels" / "thin" / f"{i}.png")
        else:
            target = _mask(folder / "labels" / info.policy / f"{i}.png")
        if resample:
            image = np.clip(_resize(image, factor), 0.0, 1.0)
            if info.policy in ("all", "large", "thick"):
                target = _resize(target, factor) >= 0.5
            if info.policy == "thick_thin":
                thick = _resize(thick, factor) >= 0.5
            if centre is not None:
                grown = ndi.binary_dilation(centre, iterations=max(1, int(round(1.0 / factor))))
                centre = skeletonize(_resize(grown, factor) >= 0.5)
        if info.policy == "thick_thin":
            target = thick | centre
        elif info.policy == "thin":
            target = ndi.binary_dilation(centre, structure=np.ones((3, 3), bool))
        out.append(Sample(i, i, image, target, centre))
    return out, warnings
