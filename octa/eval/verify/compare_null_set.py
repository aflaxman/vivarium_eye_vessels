"""Item 2: is the null set on disk what its script makes, and is it free of anatomy and of real data?

    python -I compare_null_set.py AGAIN_FOLDER

AGAIN_FOLDER was written just before by `python -I code/make_null_set.py --out AGAIN_FOLDER` (seed and number of
pictures are the script's constants: 20261203 and 300). Compares every file of eval/simsets/null_curves with it, byte
for byte and pixel for pixel, then looks for anatomy in the labels: is the mean label the same everywhere in the
picture (no avascular zone, no radial pattern), and do curves keep no relation between width and place. The same
numbers are printed for the earlier simulator's set, which does hold a fovea. Writes verify/out/null_set.json.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

EVAL = Path(__file__).resolve().parent.parent
REAL = EVAL / "simsets" / "null_curves"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def mean_map(folder: Path, sub: str, n: int = 300) -> np.ndarray:
    files = sorted((folder / sub).glob("*.png"))[:n]
    acc = np.zeros((304, 304))
    for p in files:
        a = np.asarray(Image.open(p).convert("L")).astype(float)
        acc += (a > 127) if "labels" in sub else a / 255.0
    return acc / len(files)


def radial(m: np.ndarray) -> dict:
    yy, xx = np.mgrid[0:304, 0:304]
    r = np.hypot(yy - 151.5, xx - 151.5)
    rings = [(0, 20), (20, 40), (40, 70), (70, 110), (110, 150)]
    return {f"{a}-{b} px": round(float(m[(r >= a) & (r < b)].mean()), 4) for a, b in rings}


def main() -> int:
    again = Path(sys.argv[1])
    res = {}
    a_files = sorted(str(p.relative_to(REAL)) for p in REAL.rglob("*") if p.is_file())
    b_files = sorted(str(p.relative_to(again)) for p in again.rglob("*") if p.is_file())
    res["files_on_disk"] = len(a_files)
    res["files_made_again"] = len(b_files)
    res["same_file_names"] = a_files == b_files
    differ_bytes = [f for f in a_files if f in set(b_files) and md5(REAL / f) != md5(again / f)]
    res["files_that_differ_in_bytes"] = differ_bytes
    differ_px = []
    for f in a_files:
        if f.endswith(".png") and f in set(b_files):
            if not np.array_equal(np.asarray(Image.open(REAL / f)), np.asarray(Image.open(again / f))):
                differ_px.append(f)
    res["png_files_that_differ_in_pixels"] = differ_px
    print(f"on disk {len(a_files)} files, made again {len(b_files)}; same names: {a_files == b_files}; differ in bytes: {len(differ_bytes)} {differ_bytes[:5]}; "
          f"PNG files that differ in pixels: {len(differ_px)}")
    kinds = sorted({Path(f).suffix for f in a_files})
    res["file_kinds"] = kinds
    res["label_fractions_measured"] = {lab: round(float(mean_map(REAL, f"labels/{lab}").mean()), 4) for lab in ("all", "large", "thick", "thin")}
    print("label fractions measured on the files:", res["label_fractions_measured"], "meta:", json.loads((REAL / "meta.json").read_text())["label_fractions"])
    # anatomy: the mean label by distance from the picture centre, for the null set and for the earlier simulator's set
    res["mean_label_by_distance_from_centre"] = {}
    for name, folder, n in (("null_curves", REAL, 300), ("kreitner2024 (holds a fovea)", EVAL / "simsets" / "kreitner2024", 300)):
        res["mean_label_by_distance_from_centre"][name] = {}
        for lab in ("all", "large", "thick", "thin"):
            m = mean_map(folder, f"labels/{lab}", n)
            rr = radial(m)
            # spread of the mean label between the 16 blocks of 76 x 76 px, against what independent pictures would give
            blocks = m.reshape(4, 76, 4, 76).mean(axis=(1, 3))
            res["mean_label_by_distance_from_centre"][name][lab] = {"rings": rr, "block_min": round(float(blocks.min()), 4), "block_max": round(float(blocks.max()), 4)}
            print(f"{name:30s} {lab:6s} mean label by distance from the centre: {rr}; 16 blocks: {blocks.min():.4f} to {blocks.max():.4f}")
    # the picture itself: mean grey by distance from the centre
    for name, folder in (("null_curves", REAL), ("kreitner2024 (holds a fovea)", EVAL / "simsets" / "kreitner2024")):
        rr = radial(mean_map(folder, "images", 300))
        res.setdefault("mean_grey_by_distance_from_centre", {})[name] = rr
        print(f"{name:30s} mean grey by distance from the centre: {rr}")
    (EVAL / "verify" / "out" / "null_set.json").write_text(json.dumps(res, indent=1))
    return 0 if (a_files == b_files and not differ_bytes and not differ_px) else 1


if __name__ == "__main__":
    sys.exit(main())
