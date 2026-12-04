"""Two labels of every set that is going to be trained on, read against their pictures. Numbers only.

    python -I read_labels.py            -> ../out/labels_read.json, ../out/labels_read.txt

My own measures, written here from their definitions (nothing of the colleague's code, of the set maker's or of
the harness's is imported):
  fraction   share of the pixels that a label marks (value above 127)
  line       length of the label's centre line in mm per mm2 of picture: the label itself where it is a line
             label (thin), else its skeleton (scikit-image skeletonize); length = orthogonal steps + sqrt(2) x
             diagonal steps between neighbouring line pixels (a diagonal step counts only where no orthogonal
             path joins the two pixels)
  stroke     marked pixels / length of the centre line in px (mask labels only)
  z_on/off   mean grey of the picture on and off the label, in SDs of the picture about its mean
  z_on of the same label laid on (a) the picture mirrored left to right and (b) another acquisition of the
             same eye: a label made from its own picture lies highest on its own picture
For each set: the two pictures PICTURES (a training picture of an eye with an odd seed and a validation picture
of an eye with an even seed), each label folder, and the union / grown form that the harness trains on; the
label that the SAME picture carried before (the set named by meta.json "pictures_from") by the same measures;
and whether all 96 picture files are byte for byte those of that set.

For the real sets the same measures on the TRAINING parts only (Giarratano 1 to 21, ROSE-1 train folder 01 to
25, OCTA-500 every fifth eye of 10301 to 10440). ROSE files are read as numbers; nothing image-like is written.
No PyTorch is loaded here.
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

OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
SETS = OCTA / "grader" / "sets"
R2 = OCTA / "round2" / "judging" / "sets"
OUT = OCTA / "grader" / "runs" / "out"
PX_MM = 9.868421052631579e-3
PICTURES = ("e6305_a1", "e6324_a2")
OTHER = {"e6305_a1": "e6305_a2", "e6324_a2": "e6324_a3"}


def grey(path: Path) -> np.ndarray:
    im = Image.open(path)
    a = np.asarray(im)
    if a.dtype == np.uint16:
        return a.astype(np.float64) / 65535.0
    if a.dtype == bool:
        return a.astype(np.float64)
    if im.mode != "L":
        a = np.asarray(im.convert("L"))
    return a.astype(np.float64) / 255.0


def mask(path: Path) -> np.ndarray:
    im = Image.open(path)
    a = np.asarray(im if im.mode in ("L", "1") else im.convert("L"))
    return a != 0 if a.dtype == bool else a > 127


def length_px(line: np.ndarray) -> float:
    a = line.astype(bool)
    h = np.count_nonzero(a[:, 1:] & a[:, :-1])
    v = np.count_nonzero(a[1:, :] & a[:-1, :])
    d1 = np.count_nonzero(a[1:, 1:] & a[:-1, :-1] & ~a[1:, :-1] & ~a[:-1, 1:])
    d2 = np.count_nonzero(a[1:, :-1] & a[:-1, 1:] & ~a[1:, 1:] & ~a[:-1, :-1])
    return float(h + v + np.sqrt(2.0) * (d1 + d2))


def measures(label: np.ndarray, image: np.ndarray, is_line: bool, valid: np.ndarray | None = None) -> dict:
    v = np.ones(label.shape, bool) if valid is None else valid
    lab = label & v
    n = float(np.count_nonzero(v))
    z = (image - image[v].mean()) / (image[v].std() + 1e-12)
    line = lab if is_line else (skeletonize(lab) if lab.any() else lab)
    length = length_px(line)
    out = {"fraction": np.count_nonzero(lab) / n, "line_mm_per_mm2": length / (n * PX_MM)}
    if not is_line:
        out["stroke_px"] = np.count_nonzero(lab) / length if length > 0 else None
    out["z_on"] = float(z[lab].mean()) if lab.any() else None
    out["z_off"] = float(z[v & ~lab].mean()) if (v & ~lab).any() else None
    return out


def z_on(label: np.ndarray, image: np.ndarray) -> float | None:
    z = (image - image.mean()) / (image.std() + 1e-12)
    return float(z[label].mean()) if label.any() else None


def forms(folder: Path, stem: str) -> dict[str, tuple[np.ndarray, bool]]:
    """Every label folder of a set for one picture, and the form the harness trains on, as (mask, is a line label)."""
    out: dict[str, tuple[np.ndarray, bool]] = {}
    for sub in ("all", "large", "thick", "thin"):
        p = folder / "labels" / sub / f"{stem}.png"
        if p.exists():
            out[sub] = (mask(p), sub == "thin")
    if "thick" in out and "thin" in out:
        out["thick_or_thin (trained on for rose1_svc)"] = (out["thick"][0] | out["thin"][0], False)
    if "thin" in out and "thick" not in out:
        out["thin grown by a pixel (trained on for rose1_dvc)"] = (ndi.binary_dilation(out["thin"][0], structure=np.ones((3, 3), bool)), False)
    return out


def md5(path: Path) -> str:
    return hashlib.md5(path.read_bytes()).hexdigest()


def one_set(folder: Path) -> dict:
    meta = json.loads((folder / "meta.json").read_text())
    source = R2 / meta["pictures_from"] if "pictures_from" in meta else None
    doc: dict = {"folder": str(folder), "slab": meta["slab"], "pictures_from": meta.get("pictures_from"), "pictures": {}}
    ids = sorted(p.stem for p in (folder / "images").glob("*.png"))
    doc["n_pictures"] = len(ids)
    if source is not None:
        same = [i for i in ids if (source / "images" / f"{i}.png").exists() and md5(source / "images" / f"{i}.png") == md5(folder / "images" / f"{i}.png")]
        doc["picture_files_identical_to_source"] = f"{len(same)} of {len(ids)}"
    # label fractions of the whole set, by part (training pictures: the first nine tenths of the sorted names)
    n_val = max(1, len(ids) // 10)
    parts = {"training_pictures": ids[:-n_val], "validation_pictures": ids[-n_val:]}
    doc["fraction_by_part"] = {}
    for sub in sorted(p.name for p in (folder / "labels").iterdir() if p.is_dir()):
        doc["fraction_by_part"][sub] = {k: float(np.mean([mask(folder / "labels" / sub / f"{i}.png").mean() for i in v])) for k, v in parts.items()}
    for stem in PICTURES:
        image = grey(folder / "images" / f"{stem}.png")
        other = grey(folder / "images" / f"{OTHER[stem]}.png")
        row: dict = {"picture_mean_grey_255": float(image.mean() * 255.0), "picture_sd_grey_255": float(image.std() * 255.0), "labels": {}}
        new = forms(folder, stem)
        old = forms(source, stem) if source is not None else {}
        for name, (lab, is_line) in new.items():
            m = measures(lab, image, is_line)
            m["z_on_mirrored_picture"] = z_on(lab, image[:, ::-1])
            m["z_on_other_acquisition"] = z_on(lab, other)
            if name in old:
                o, _ = old[name]
                mo = measures(o, image, is_line)
                m["label_before"] = mo
                both = np.count_nonzero(lab & o)
                m["dice_with_label_before"] = 2.0 * both / max(1, np.count_nonzero(lab) + np.count_nonzero(o))
                m["share_of_new_inside_before"] = both / max(1, np.count_nonzero(lab))
                m["share_of_before_inside_new"] = both / max(1, np.count_nonzero(o))
            row["labels"][name] = m
        doc["pictures"][stem] = row
    return doc


def real_training_parts() -> dict:
    out: dict = {}
    # Giarratano, regions 1 to 21
    root = OCTA / "data" / "giarratano_edinburgh" / "unpacked"
    rows = [measures(grey(root / "segmented_images" / f"{i}.png") > 0.5, grey(root / "original_images" / f"{i}.tif"), False) for i in range(1, 22)]
    out["giarratano training regions 1-21: all"] = mean_rows(rows)
    # OCTA-500, every fifth eye of 10301 to 10440
    root = OCTA / "research" / "repos" / "octa-frnet" / "dataset" / "OCTA500_3M"
    rows = []
    for i in range(10301, 10441, 5):
        found = [p for p in (root / s / "image" / f"{i}.bmp" for s in ("train", "val", "test")) if p.exists()]  # the copy's own folder names; the split is by number
        assert len(found) == 1, (i, found)
        rows.append(measures(grey(found[0].parent.parent / "label" / f"{i}.bmp") > 0.5, grey(found[0]), False))
    out["octa500_3m training eyes 10301-10440, every fifth: large"] = mean_rows(rows)
    # ROSE-1, train folder 01 to 25 (numbers only)
    r = {"thick": [], "thin": [], "thick_or_thin (gt)": [], "deep thin": [], "deep thin grown by a pixel": []}
    for i in range(1, 26):
        folder = OCTA / "restricted" / "rose" / "unpacked" / "ROSE" / "ROSE-1" / "SVC" / "train"
        image = grey(folder / "img" / f"{i:02d}.tif")
        valid = np.ones(image.shape, bool)
        valid[272:298, 6:23] = False  # the slab icon with a margin of one (protocol, section 2)
        r["thick"].append(measures(grey(folder / "thick_gt" / f"{i:02d}.tif") > 0.5, image, False, valid))
        r["thin"].append(measures(grey(folder / "thin_gt" / f"{i:02d}.tif") > 0.5, image, True, valid))
        r["thick_or_thin (gt)"].append(measures(grey(folder / "gt" / f"{i:02d}.tif") > 0.5, image, False, valid))
        folder = OCTA / "restricted" / "rose" / "unpacked" / "ROSE" / "ROSE-1" / "DVC" / "train"
        image = grey(folder / "img" / f"{i:02d}.tif")
        gt = grey(folder / "gt" / f"{i:02d}.tif") > 0.5
        r["deep thin"].append(measures(gt, image, True, valid))
        r["deep thin grown by a pixel"].append(measures(ndi.binary_dilation(gt, structure=np.ones((3, 3), bool)), image, False, valid))
    for k, rows in r.items():
        out[f"rose1 train folder 01-25: {k}"] = mean_rows(rows)
    return out


def mean_rows(rows: list[dict]) -> dict:
    keys = [k for k in rows[0] if isinstance(rows[0][k], (int, float))]
    out = {k: float(np.mean([r[k] for r in rows if r.get(k) is not None])) for k in keys}
    out["n"] = len(rows)
    return out


def f(x, d: int = 3) -> str:
    return "-" if x is None else f"{x:.{d}f}"


def main() -> int:
    folders = [Path(a) for a in sys.argv[1:]] or sorted(p for p in SETS.iterdir() if p.is_dir())
    doc = {"pictures_read": list(PICTURES), "sets": {p.name: one_set(p) for p in folders}, "real_training_parts": real_training_parts()}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "labels_read.json").write_text(json.dumps(doc, indent=1))
    lines = ["set | picture | label | fraction (before) | line mm/mm2 (before) | stroke px (before) | z on / off | z on: mirrored picture / other acquisition | Dice with the label before"]
    for name, s in doc["sets"].items():
        lines.append(f"# {name}: pictures identical to {s['pictures_from']}: {s.get('picture_files_identical_to_source')}; label fraction, training / validation pictures: "
                     + "; ".join(f"{k} {f(v['training_pictures'])} / {f(v['validation_pictures'])}" for k, v in s["fraction_by_part"].items()))
        for stem, row in s["pictures"].items():
            for lab, m in row["labels"].items():
                b = m.get("label_before", {})
                lines.append(f"{name} | {stem} | {lab} | {f(m['fraction'])} ({f(b.get('fraction'))}) | {f(m['line_mm_per_mm2'], 2)} ({f(b.get('line_mm_per_mm2'), 2)}) | "
                             f"{f(m.get('stroke_px'), 2)} ({f(b.get('stroke_px'), 2)}) | {f(m['z_on'], 2)} / {f(m['z_off'], 2)} | {f(m['z_on_mirrored_picture'], 2)} / {f(m['z_on_other_acquisition'], 2)} | "
                             f"{f(m.get('dice_with_label_before'))}")
    lines.append("")
    lines.append("real training parts, the same measures (mean over the pictures):")
    for k, m in doc["real_training_parts"].items():
        lines.append(f"{k} (n {m['n']}) | fraction {f(m['fraction'])} | line {f(m['line_mm_per_mm2'], 2)} mm/mm2 | stroke {f(m.get('stroke_px'), 2)} px | z on / off {f(m['z_on'], 2)} / {f(m['z_off'], 2)}")
    (OUT / "labels_read.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
