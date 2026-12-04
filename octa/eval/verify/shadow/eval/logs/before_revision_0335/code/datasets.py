"""Loaders and fixed splits of the real, hand-labelled OCTA sets.

Every loader returns a list of Sample. A sample has
  image   float32, H x W, grey values in [0, 1] as stored (no normalisation here)
  target  bool, the mask a network is trained on and Dice is computed against
  centre  bool or None, hand-drawn centre lines where the set has them (one pixel wide)
  valid   bool or None, False where a pixel does not count (the slab icon of the instrument)
  group   the unit that a split may not divide (scan, subject or eye)

Label kinds
  giarratano   every visible vessel, pixel mask                     -> target = the mask
  octa500_*    large vessels as strokes, pixel mask                 -> target = the mask
  rose1_svc    thick vessels as pixels plus centre lines (gt)       -> target = gt, centre = thin_gt
  rose1_svc_dvc  the same on the image of both complexes
  rose1_svc_thick  the pixel-level part of the superficial label alone (thick_gt); not a published
               benchmark, kept to see what scores a label without centre lines gives
  rose1_dvc    centre lines only, around the avascular zone         -> centre = gt,
               target = gt dilated by one pixel (strokes three pixels wide)
  rose2        centre lines only (Heidelberg)                       -> as rose1_dvc

Splits are fixed here (SPLITS) and written to splits.json by write_splits(); nothing is drawn at
random. The test parts are the ones the data sets' authors used wherever the files say which they are.
"""
from __future__ import annotations

import json
import sys
import zlib
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, str(Path(__file__).resolve().parent))  # python -I leaves the script folder out
import paths  # noqa: E402

PIXEL_3MM_304 = 3000.0 / 304.0  # 9.868 um per pixel


@dataclass
class Sample:
    sid: str
    group: str
    image: np.ndarray
    target: np.ndarray
    centre: np.ndarray | None = None
    valid: np.ndarray | None = None


@dataclass(frozen=True)
class Info:
    name: str
    device: str
    pixel_size_um: float
    slab: str
    policy: str  # label policy a simulated set must supply: all | large | thick_thin | thin
    label_kind: str  # "mask" or "centreline": decides the primary score
    crop: int  # side of the training window in pixels
    norm_scope: str  # "image": standardise with whole-image statistics; "crop": with the window's own
    restricted: bool
    table: str  # "main" or "octa500": OCTA-500 results are kept apart
    note: str


INFO = {
    "giarratano": Info(
        "giarratano", "optovue_rtvue_xr", PIXEL_3MM_304, "svc", "all", "mask", 88, "crop", False, "main",
        "55 regions of 91 x 91 px from 3 mm scans, superficial slab; every visible vessel by one rater",
    ),
    "rose1_svc": Info(
        "rose1_svc", "optovue_rtvue_xr", PIXEL_3MM_304, "svc", "thick_thin", "mask", 96, "image", True, "main",
        "ROSE-1 superficial complex, 304 x 304; thick vessels as pixels plus centre lines of all labelled vessels",
    ),
    "rose1_svc_thick": Info(
        "rose1_svc_thick", "optovue_rtvue_xr", PIXEL_3MM_304, "svc", "thick", "mask", 96, "image", True, "main",
        "ROSE-1 superficial complex scored against thick_gt alone (the wider vessels as pixels)",
    ),
    "rose1_dvc": Info(
        "rose1_dvc", "optovue_rtvue_xr", PIXEL_3MM_304, "dvc", "thin", "centreline", 96, "image", True, "main",
        "ROSE-1 deep complex, 304 x 304; centre lines, drawn only around the avascular zone",
    ),
    "rose1_svc_dvc": Info(
        "rose1_svc_dvc", "optovue_rtvue_xr", PIXEL_3MM_304, "inner_retina", "thick_thin", "mask", 96, "image", True,
        "main", "ROSE-1 image of both complexes; labels as rose1_svc",
    ),
    "rose2": Info(
        "rose2", "heidelberg_spectralis", 3000.0 / 512.0, "svc", "thin", "centreline", 128, "image", True, "main",
        "ROSE-2, Heidelberg, 512 x 512 as distributed; centre lines only",
    ),
    "octa500_3m": Info(
        "octa500_3m", "optovue_rtvue_xr", PIXEL_3MM_304, "inner_retina", "large", "mask", 96, "image", False,
        "octa500", "OCTA-500 3 mm, maximum projection ILM-OPL, 304 x 304; large vessels by hand",
    ),
    "octa500_6m": Info(
        "octa500_6m", "optovue_rtvue_xr", 6000.0 / 400.0, "inner_retina", "large", "mask", 96, "image", False,
        "octa500", "OCTA-500 6 mm, 400 x 400; large vessels by hand",
    ),
}

# ROSE-1 images carry the slab icon of the instrument: the same 360 pixels in all 39 images of each
# slab (rows 273-296, columns 7-21; inspect_rose.py). They are taken out with a margin of one pixel.
ROSE1_ICON = (slice(272, 298), slice(6, 23))

# Giarratano: the regions of one scan share a row or a column of pixels with the foveal region
# (inspect_giarratano_groups.py), which gives the scans below. Regions without a neighbour are
# listed with the scan that the numbering suggests only where two corner pixels agree (10, 11, 12);
# the others stand alone. The numbering runs scan by scan.
GIARRATANO_SCANS = [
    [1, 2, 3, 4, 5], [6, 7, 8, 9], [10, 11, 12], [13, 14], [15], [16], [17, 18, 19, 20, 21],
    [22, 23, 24, 25, 26], [27], [28, 29], [30],
    [31, 32, 33], [34, 35, 36, 37], [38, 39, 40, 41, 42], [43, 44, 45], [46], [47], [48, 49, 50],
    [51, 52, 53, 54, 55],
]  # fmt: skip


def _ids(first: int, last: int, width: int = 0) -> list[str]:
    return [str(i).zfill(width) for i in range(first, last + 1)]


SPLITS: dict[str, dict[str, list[str]]] = {
    # contiguous in the file numbering and cut between scans: files 1-30 are the training side
    # (as many as the authors' 30), files 31-55 the test side (as many as their 25)
    "giarratano": {"train": _ids(1, 21), "val": _ids(22, 30), "test": _ids(31, 55)},
    # the authors' folders; the last five training subjects are the validation part
    "rose1_svc": {"train": _ids(1, 25, 2), "val": _ids(26, 30, 2), "test": _ids(1, 9, 2)},
    "rose1_dvc": {"train": _ids(1, 25, 2), "val": _ids(26, 30, 2), "test": _ids(1, 9, 2)},
    "rose1_svc_thick": {"train": _ids(1, 25, 2), "val": _ids(26, 30, 2), "test": _ids(1, 9, 2)},
    "rose1_svc_dvc": {"train": _ids(1, 25, 2), "val": _ids(26, 30, 2), "test": _ids(1, 9, 2)},
    # the split of the OCTA-500 paper: 140 / 10 / 50 eyes
    "octa500_3m": {"train": _ids(10301, 10440), "val": _ids(10441, 10450), "test": _ids(10451, 10500)},
    # the split of the copy's repository (180 / 20 / 100); the paper's test eyes are 10251-10300
    "octa500_6m": {"train": _ids(10001, 10180), "val": _ids(10181, 10200), "test": _ids(10201, 10300)},
}


def _grey(path: Path) -> np.ndarray:
    """Any image file as float32 grey in [0, 1]."""
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "P", "RGB", "CMYK"):
        im = im.convert("L")
    a = np.asarray(im)
    if a.dtype == bool:
        return a.astype(np.float32)
    if a.dtype == np.uint16:
        return a.astype(np.float32) / 65535.0
    return a.astype(np.float32) / 255.0


def _mask(path: Path) -> np.ndarray:
    return _grey(path) > 0.5


def _giarratano(part: str) -> list[Sample]:
    scan_of = {i: f"scan{n + 1:02d}" for n, g in enumerate(GIARRATANO_SCANS) for i in g}
    out = []
    for sid in SPLITS["giarratano"][part]:
        image = _grey(paths.GIARRATANO / "original_images" / f"{sid}.tif")
        target = _mask(paths.GIARRATANO / "segmented_images" / f"{sid}.png")
        out.append(Sample(sid, scan_of[int(sid)], image, target))
    return out


def _rose1(slab: str, part: str, thick_only: bool = False) -> list[Sample]:
    name = {"SVC": "rose1_svc", "DVC": "rose1_dvc", "SVC_DVC": "rose1_svc_dvc"}[slab]
    folder = paths.ROSE1 / slab / ("test" if part == "test" else "train")
    ext = "png" if slab == "SVC_DVC" else "tif"
    out = []
    for sid in SPLITS[name][part]:
        image = _grey(folder / "img" / f"{sid}.{ext}")
        valid = np.ones(image.shape, bool)
        valid[ROSE1_ICON] = False
        gt = _mask(folder / "gt" / f"{sid}.tif")
        if slab == "DVC":
            centre = gt
            target = ndi.binary_dilation(gt, structure=np.ones((3, 3), bool))
        elif thick_only:
            centre = None
            target = _mask(folder / "thick_gt" / f"{sid}.tif")
        else:
            centre = _mask(folder / "thin_gt" / f"{sid}.tif")
            target = gt
        group = ("test" if part == "test" else "train") + sid  # one eye per subject
        out.append(Sample(f"{'test' if part == 'test' else 'train'}_{sid}", group, image, target, centre, valid))
    return out


def _rose2(part: str) -> list[Sample]:
    folder = paths.ROSE2 / ("test" if part == "test" else "train")
    files = sorted(p.name for p in (folder / "original").iterdir())
    if part != "test":  # last 10 of the 90 training files are the validation part
        files = files[:80] if part == "train" else files[80:]
    out = []
    for f in files:
        centre = _mask(folder / "gt" / f)
        target = ndi.binary_dilation(centre, structure=np.ones((3, 3), bool))
        out.append(Sample(Path(f).stem, Path(f).stem, _grey(folder / "original" / f), target, centre))
    return out


def _octa500(name: str, part: str) -> list[Sample]:
    root = paths.OCTA500_3M if name == "octa500_3m" else paths.OCTA500_6M
    out = []
    for sid in SPLITS[name][part]:
        found = [p for p in (root / s / "image" / f"{sid}.bmp" for s in ("train", "val", "test")) if p.exists()]
        if len(found) != 1:
            raise FileNotFoundError(f"{name}: image {sid} found {len(found)} times")
        image = _grey(found[0])
        target = _mask(found[0].parent.parent / "label" / f"{sid}.bmp")
        out.append(Sample(sid, sid, image, target))
    return out


def load(name: str, part: str) -> list[Sample]:
    """The samples of one part ("train", "val" or "test") of one data set."""
    if part not in ("train", "val", "test"):
        raise ValueError(f"part must be train, val or test, not {part!r}")
    if name == "giarratano":
        out = _giarratano(part)
    elif name in ("rose1_svc", "rose1_dvc", "rose1_svc_dvc"):
        out = _rose1({"rose1_svc": "SVC", "rose1_dvc": "DVC", "rose1_svc_dvc": "SVC_DVC"}[name], part)
    elif name == "rose1_svc_thick":
        out = _rose1("SVC", part, thick_only=True)
    elif name == "rose2":
        out = _rose2(part)
    elif name in ("octa500_3m", "octa500_6m"):
        out = _octa500(name, part)
    else:
        raise ValueError(f"unknown data set {name!r}; known: {sorted(INFO)}")
    for s in out:
        if s.image.shape != s.target.shape:
            raise ValueError(f"{name} {s.sid}: image {s.image.shape} and label {s.target.shape} differ")
    return out


def load_rose_o_faz(part: str) -> list[Sample]:
    """ROSE-O avascular-zone masks on the image of both complexes (for a later test; not run)."""
    folder = paths.ROSE_O / ("test" if part == "test" else "train")
    out = []
    for p in sorted((folder / "gt" / "FAZ").iterdir()):
        out.append(Sample(p.stem, p.stem, _grey(folder / "img" / "IVC" / p.name), _mask(p)))
    return out


def few_label_draw(name: str, k: int, draw: int) -> list[str]:
    """The identifiers of the k training images of draw number `draw`: fixed by name, k and draw."""
    pool = SPLITS[name]["train"]
    if k > len(pool):
        raise ValueError(f"{name} has {len(pool)} training images, fewer than k = {k}")
    seed = zlib.crc32(f"{name}|k={k}|draw={draw}".encode())
    rng = np.random.RandomState(seed)
    return sorted(rng.choice(pool, size=k, replace=False).tolist())


def subset(samples: list[Sample], ids: list[str]) -> list[Sample]:
    """Samples whose identifier (without a train_/test_ prefix) is in ids, in the order of ids."""
    by = {s.sid.split("_")[-1]: s for s in samples}
    return [by[i] for i in ids]


def write_splits(path: Path | None = None) -> Path:
    """Write the splits, the groups and the few-label draws down as JSON."""
    path = path or (paths.EVAL / "splits.json")
    doc: dict = {"splits": SPLITS, "giarratano_scans": GIARRATANO_SCANS, "rose1_icon_rows_cols": [[272, 297], [6, 22]]}
    doc["few_label_draws"] = {}
    for name in ("giarratano", "rose1_svc", "rose1_dvc", "octa500_3m"):
        doc["few_label_draws"][name] = {
            str(k): [few_label_draw(name, k, d) for d in range(3)] for k in (1, 2, 5, 10, 20)
        }
    doc["rose2"] = "train: first 80 of the sorted file names of train/original; val: the last 10; test: the test folder"
    path.write_text(json.dumps(doc, indent=1))
    return path


if __name__ == "__main__":
    print("wrote", write_splits())
    for n in ("giarratano", "rose1_svc", "rose1_dvc", "rose1_svc_dvc", "rose2", "octa500_3m", "octa500_6m"):
        for part in ("train", "val", "test"):
            ss = load(n, part)
            frac = float(np.mean([s.target.mean() for s in ss]))
            cen = "" if ss[0].centre is None else " centre %.4f" % float(np.mean([s.centre.mean() for s in ss]))
            print(f"{n:14s} {part:5s} n={len(ss):3d} shape={ss[0].image.shape} target fraction {frac:.4f}{cen}"
                  f" groups={len({s.group for s in ss})}")
