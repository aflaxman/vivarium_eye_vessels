"""Put the public synthetic set of Kreitner et al. 2024 into the layout of simset.py.

Run with: python -I prepare_kreitner.py [--stats] [--strokes] [--limit N]

Source (MIT licence, read as data; no code of the repository is run or copied):
  images/G_<id>.png          304 x 304, the simulated image after the authors' GAN
  labels/<id>.png            1216 x 1216, every simulated vessel
  vessel_graphs/<id>.csv     node1, node2 (unit square of 3 mm), radius (same unit)

The authors cut the label by vessel radius for each test set and leave the image as it is
(configs of the repository: min_radius 0.0033 for OCTA-500, 0.0015 for ROSE-1, 0 for Giarratano;
times 3 mm: radius > 9.9 um, > 4.5 um, all). They train and predict at 1216 px. This harness works
at the sampling of the real images, so the labels are brought to 304 px here:

  all    every vessel: a pixel is vessel when at least ALL_MIN_COVER (7/16) of it is covered in the
         shipped 1216 px label;
  large  vessels of radius > 9.9 um: own rasterisation of the graph, a pixel is vessel when at
         least half of it is covered;
  thick  vessels of radius > 4.5 um, rasterised the same way (the authors' ROSE-1 cut);
  thin   centre lines, one pixel wide, of the vessels of radius > 4.5 um.

The own rasteriser draws every edge as a line with round ends on a canvas of 2432 px with the radius
reduced by 0.5 um; that reproduces the shipped label of all vessels with a Dice of 0.96
(inspect_kreitner2.py). Image row = first node coordinate, image column = the second.

--stats prints, for the first graphs, what several rules would give next to the same statistics of
the real TRAINING labels, which is how the rules above were chosen; no test label is read.

--strokes writes a second set, simsets/kreitner2024_strokes, with the same images and one label,
labels/large: the centre lines of the vessels of radius > 9.9 um drawn as strokes of the constant
width STROKE_PX (2.3 px, the width of the strokes in the OCTA-500 labels; prior_work_verified.md,
row 24), whatever the calibre. It is a check of how much of the earlier simulator's distance to the
OCTA-500 labels is label policy, not a baseline of its authors.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from skimage.morphology import skeletonize

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths  # noqa: E402

FIELD_UM = 3000.0
CANVAS = 2432  # 8 sub-pixels per pixel of the 304 px image
SHRINK_UM = 0.5
CUT_LARGE_UM = 9.9
CUT_ROSE_UM = 4.5
STROKE_PX = 2.3
ALL_MIN_COVER = 7 / 16  # the 16 sub-pixel count at which the label fraction is that of the real training labels (0.43)
OUT = paths.SIMSETS / "kreitner2024"


def read_graph(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    a, b, r = [], [], []
    with open(path, newline="") as fh:
        reader = csv.reader(fh)
        if next(reader) != ["node1", "node2", "radius"]:
            raise ValueError(f"unexpected header in {path}")
        for row in reader:
            a.append([float(v) for v in row[0].strip("[]").split()])
            b.append([float(v) for v in row[1].strip("[]").split()])
            r.append(float(row[2]))
    return np.array(a), np.array(b), np.array(r) * FIELD_UM


def cover(a: np.ndarray, b: np.ndarray, r_um: np.ndarray, min_radius_um: float) -> np.ndarray:
    """Share of each 304 px pixel covered by the lumens of the edges with radius > min_radius_um."""
    im = Image.new("L", (CANVAS, CANVAS), 0)
    d = ImageDraw.Draw(im)
    keep = r_um > min_radius_um
    for p, q, rad in zip(a[keep], b[keep], r_um[keep]):
        x0, y0, x1, y1 = p[1] * CANVAS, p[0] * CANVAS, q[1] * CANVAS, q[0] * CANVAS
        rr = max((rad - SHRINK_UM) / FIELD_UM * CANVAS, 0.5)
        d.line([(x0, y0), (x1, y1)], fill=255, width=max(1, int(round(2 * rr))))
        d.ellipse([x0 - rr, y0 - rr, x0 + rr, y0 + rr], fill=255)
        d.ellipse([x1 - rr, y1 - rr, x1 + rr, y1 + rr], fill=255)
    m = np.asarray(im) > 0
    return m.reshape(304, 8, 304, 8).mean(axis=(1, 3))


def strokes(a: np.ndarray, b: np.ndarray, r_um: np.ndarray, min_radius_um: float, width_px: float) -> np.ndarray:
    """Share of each 304 px pixel covered when the selected edges are drawn with one constant width."""
    im = Image.new("L", (CANVAS, CANVAS), 0)
    d = ImageDraw.Draw(im)
    keep = r_um > min_radius_um
    rr = 0.5 * width_px * CANVAS / 304.0
    for p, q in zip(a[keep], b[keep]):
        x0, y0, x1, y1 = p[1] * CANVAS, p[0] * CANVAS, q[1] * CANVAS, q[0] * CANVAS
        d.line([(x0, y0), (x1, y1)], fill=255, width=int(round(2 * rr)))
        d.ellipse([x0 - rr, y0 - rr, x0 + rr, y0 + rr], fill=255)
        d.ellipse([x1 - rr, y1 - rr, x1 + rr, y1 + rr], fill=255)
    return (np.asarray(im) > 0).reshape(304, 8, 304, 8).mean(axis=(1, 3))


def build_strokes(limit: int | None) -> None:
    out = paths.SIMSETS / "kreitner2024_strokes"
    ids = sorted(p.stem for p in (paths.KREITNER / "labels").iterdir())
    if limit:
        ids = ids[:limit]
    for sub in ("images", "labels/large"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    fractions = []
    t0 = time.time()
    for gid in ids:
        a, b, r = read_graph(paths.KREITNER / "vessel_graphs" / f"{gid}.csv")
        Image.open(paths.KREITNER / "images" / f"G_{gid}.png").save(out / "images" / f"{gid}.png")
        m = strokes(a, b, r, CUT_LARGE_UM, STROKE_PX) >= 0.5
        _save_mask(m, out / "labels" / "large" / f"{gid}.png")
        fractions.append(float(m.mean()))
    meta = {
        "layout": "octa-simset-1", "name": "kreitner2024_strokes", "pixel_size_um": FIELD_UM / 304,
        "device": "optovue_rtvue_xr", "slab": "inner_retina", "field_mm": 3.0, "n_images": len(ids),
        "labels": {"large": f"centre lines of the vessels of radius > {CUT_LARGE_UM} um drawn {STROKE_PX} px wide; cover >= 0.5"},
        "label_fraction_mean": {"large": float(np.mean(fractions))},
        "source": "as simsets/kreitner2024; the label is this harness's, not the authors'",
        "prepared_by": "prepare_kreitner.py --strokes",
    }
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    print("wrote", out, "in %.0f s" % (time.time() - t0), json.dumps(meta["label_fraction_mean"]))


def centre_lines(a: np.ndarray, b: np.ndarray, r_um: np.ndarray, min_radius_um: float) -> np.ndarray:
    """Centre lines of the edges with radius > min_radius_um at 304 px, one pixel wide."""
    im = Image.new("L", (304, 304), 0)
    d = ImageDraw.Draw(im)
    keep = r_um > min_radius_um
    for p, q in zip(a[keep], b[keep]):
        d.line([(p[1] * 304 - 0.5, p[0] * 304 - 0.5), (q[1] * 304 - 0.5, q[0] * 304 - 0.5)], fill=255, width=1)
    return skeletonize(np.asarray(im) > 0)


def shipped_cover(gid: str) -> np.ndarray:
    lab = np.asarray(Image.open(paths.KREITNER / "labels" / f"{gid}.png")).astype(bool)
    if lab.shape != (1216, 1216):
        raise ValueError(f"label {gid} has shape {lab.shape}")
    return lab.reshape(304, 4, 304, 4).mean(axis=(1, 3))


def label_stats(mask: np.ndarray) -> tuple[float, float, float]:
    """(pixel fraction, skeleton pixels per pixel, area / skeleton pixels = stroke width in px)."""
    sk = skeletonize(mask)
    return float(mask.mean()), float(sk.mean()), float(mask.sum() / max(sk.sum(), 1))


def stats(limit: int) -> None:
    import datasets

    ids = sorted(p.stem for p in (paths.KREITNER / "labels").iterdir())[:limit]
    rows: dict[str, list] = {}
    for gid in ids:
        a, b, r = read_graph(paths.KREITNER / "vessel_graphs" / f"{gid}.csv")
        c_all = shipped_cover(gid)
        c_own = cover(a, b, r, 0.0)
        c_45 = cover(a, b, r, CUT_ROSE_UM)
        c_99 = cover(a, b, r, CUT_LARGE_UM)
        for name, c, ts in (
            ("all vessels, shipped label", c_all, (1 / 16, 0.25, 0.375, 0.5)),
            ("all vessels, own raster", c_own, (1 / 64, 0.25, 0.375, 0.5)),
            ("radius > 4.5 um", c_45, (1 / 64, 0.25, 0.5)),
            ("radius > 9.9 um", c_99, (1 / 64, 0.25, 0.5)),
        ):
            for t in ts:
                rows.setdefault(f"{name}, cover >= {t:.3f}", []).append(label_stats(c >= t))
        rows.setdefault("centre lines radius > 4.5 um", []).append(label_stats(centre_lines(a, b, r, CUT_ROSE_UM)))
        rows.setdefault("centre lines radius > 0", []).append(label_stats(centre_lines(a, b, r, 0.0)))
    print(f"synthetic labels at 304 px, first {len(ids)} graphs: fraction, centre-line px per px, stroke width px")
    for k, v in rows.items():
        m = np.mean(v, axis=0)
        print(f"  {k:45s} {m[0]:.4f}  {m[1]:.4f}  {m[2]:.2f}")
    print("real TRAINING labels (same estimators)")
    for name in ("giarratano", "octa500_3m", "rose1_svc", "rose1_dvc"):
        ss = datasets.load(name, "train")[:40]
        v = np.mean([label_stats(s.target) for s in ss], axis=0)
        print(f"  {name:45s} {v[0]:.4f}  {v[1]:.4f}  {v[2]:.2f}")
        if ss[0].centre is not None:
            c = float(np.mean([s.centre.mean() for s in ss]))
            print(f"  {name + ' hand-drawn centre lines':45s} {c:.4f}")
    ss = datasets.load("rose1_svc", "train")
    thick = [label_stats(s.target & ~(s.centre & ~_thick_of(s))) for s in ss]
    print("  rose1_svc thick part only                     %.4f  %.4f  %.2f" % tuple(np.mean(thick, axis=0)))


def _thick_of(sample) -> np.ndarray:
    """The thick part of a ROSE-1 SVC label: read again from thick_gt."""
    sid = sample.sid.split("_")[-1]
    folder = paths.ROSE1 / "SVC" / "train" / "thick_gt" / f"{sid}.tif"
    return np.asarray(Image.open(folder)).astype(bool)


def _save_mask(mask: np.ndarray, path: Path) -> None:
    Image.fromarray(mask.astype(np.uint8) * 255).save(path)


def build(limit: int | None) -> None:
    ids = sorted(p.stem for p in (paths.KREITNER / "labels").iterdir())
    if limit:
        ids = ids[:limit]
    for sub in ("images", "labels/all", "labels/large", "labels/thick", "labels/thin"):
        (OUT / sub).mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    fractions = {"all": [], "large": [], "thick": [], "thin": []}
    for n, gid in enumerate(ids):
        a, b, r = read_graph(paths.KREITNER / "vessel_graphs" / f"{gid}.csv")
        image = Image.open(paths.KREITNER / "images" / f"G_{gid}.png")
        if image.size != (304, 304) or image.mode != "L":
            raise ValueError(f"image {gid}: {image.size} {image.mode}")
        image.save(OUT / "images" / f"{gid}.png")
        masks = {
            "all": shipped_cover(gid) >= ALL_MIN_COVER,
            "large": cover(a, b, r, CUT_LARGE_UM) >= 0.5,
            "thick": cover(a, b, r, CUT_ROSE_UM) >= 0.5,
            "thin": centre_lines(a, b, r, CUT_ROSE_UM),
        }
        for k, m in masks.items():
            _save_mask(m, OUT / "labels" / k / f"{gid}.png")
            fractions[k].append(float(m.mean()))
        if (n + 1) % 50 == 0:
            print(f"{n + 1} of {len(ids)} in {time.time() - t0:.0f} s", flush=True)
    meta = {
        "layout": "octa-simset-1",
        "name": "kreitner2024",
        "pixel_size_um": FIELD_UM / 304,
        "device": "optovue_rtvue_xr",
        "slab": "inner_retina",
        "field_mm": 3.0,
        "n_images": len(ids),
        "labels": {
            "all": f"every simulated vessel; pixel is vessel when >= {ALL_MIN_COVER} of it is covered in the shipped 1216 px label",
            "large": f"vessels of radius > {CUT_LARGE_UM} um (the authors' cut for OCTA-500); own raster, cover >= 0.5",
            "thick": f"vessels of radius > {CUT_ROSE_UM} um (the authors' cut for ROSE-1); own raster, cover >= 0.5",
            "thin": f"centre lines, one pixel wide, of the vessels of radius > {CUT_ROSE_UM} um",
        },
        "label_fraction_mean": {k: float(np.mean(v)) for k, v in fractions.items()},
        "source": "github.com/TUM-AIMED/OCTA-seg, commit 9cdc3137, datasets/ (images after the authors' GAN, "
        "which was trained on unlabelled real OCTA images); MIT licence, Copyright (c) 2023 Linus Kreitner",
        "prepared_by": "prepare_kreitner.py",
    }
    (OUT / "meta.json").write_text(json.dumps(meta, indent=1))
    print("wrote", OUT, "in %.0f s" % (time.time() - t0), json.dumps(meta["label_fraction_mean"]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stats", action="store_true")
    ap.add_argument("--strokes", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    if args.strokes:
        build_strokes(args.limit or None)
    elif args.stats:
        stats(args.limit or 20)
    else:
        build(args.limit or None)
