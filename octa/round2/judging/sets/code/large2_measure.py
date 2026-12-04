"""Measurements behind the second rule of the large-vessel label: what a vessel looks like where the
graders of OCTA-500 marked it and where they did not, how wide they drew; and what the vessels of a
rendered picture look like by their lumen. One estimator on both sides (apparent.py, built on the
measuring judge's measures.py), always on the picture as a network is given it (with its noise).

    /opt/vev/bin/python -I -B large2_measure.py real                    -> work/large2/real_pieces.npz
    /opt/vev/bin/python -I -B large2_measure.py sim DESIGN FORM [LABEL] -> work/large2/sim_DESIGN_FORM.npz
    /opt/vev/bin/python -I -B large2_measure.py add-label DESIGN FORM NAME=FOLDER   E for one more label, added to that file

real  OCTA-500 3 mm, TRAINING part only (eyes 10301 to 10440), with the harness's loader; no other eye is
      opened. Per eye:
      A  along the skeleton of the graders' label, in pieces of about 80 um: the apparent width of the vessel
         in the picture under it, the grey on its ridge, the width of the graders' stroke across it;
      B  along every centre line that the picture itself shows (thin ridges and skeletons of wide vessels):
         apparent width, grey on the ridge, and whether the graders marked the piece (at least half of its
         pixels on the label grown by one pixel).
      Per eye also: the plateau V of its wide vessels, mean, SD and median of the picture (the harness
      standardises a picture with its own mean and SD), and the grey of its typical thin ridge.
sim   the inner pictures of a design and form (acquisition 0 of every eye that is rendered), put back as
      rendered (even seeds are stored mirrored). Per eye:
      C  as B, on the picture as stored; with the lumen of the vessel under each piece (the renderer's label
         calibre: widest lumen over the pixel, median over the piece), the same within a pixel of the piece
         (the tolerance that "marked" has on the real side, where the graders' label is grown by a pixel), and
         whether the piece lies on an artery or vein;
      D  along the true centre lines of the arteries and veins with a lumen of 9 um or more (pieces of the
         kept geometry): apparent width and grey on the ridge in the stored picture; with the lumen; and, for
         comparison, the same two read from the renderer's noise-free signal of the slab;
      E  as A, along the skeleton of the labels of the set named by LABEL (default: labels/large of the
         inner set, the pilot's rule; any further "name=folder" adds a label, e.g. large2=r2_units_loss_inner_large2).
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402
from skimage.morphology import skeletonize  # noqa: E402

import apparent as ap  # noqa: E402
import common as c  # noqa: E402

ms = ap.ms
OUT = c.WORK / "large2"


def harness_loaders():
    sys.path.insert(0, str(c.EVAL / "code"))
    import datasets

    return datasets


def columns(rows: list[dict]) -> dict:
    keys = sorted({k for r in rows for k in r})
    return {k: np.array([r.get(k, np.nan) for r in rows], dtype=float) for k in keys}


def picture_level(img: np.ndarray) -> dict:
    return dict(mean=float(img.mean()), sd=float(img.std()), median=float(np.median(img)), p99=float(np.percentile(img, 99)), saturated=float(np.mean(img >= 255)))


def along_picture(img: np.ndarray, eye: int, more=None) -> tuple[list[dict], dict]:
    """B and C: one row per piece of a centre line that the picture shows."""
    pieces, info = ap.candidates(img)
    rows = []
    for piece, kind in zip(pieces, info["kinds"]):
        m = ap.apparent(img, piece)
        if m is None:
            continue
        row = dict(eye=eye, width_um=m["width_um"], grey=m["grey"], contrast=m["contrast"], wide=float(kind == "wide"), pixels=m["pixels"])
        if more is not None:
            row.update(more(piece))
        rows.append(row)
    thin = np.array([r["grey"] for r in rows if not r["wide"]])
    info["bed_grey"] = float(np.median(thin)) if thin.size else float("nan")
    info["pieces"] = len(pieces)
    return rows, info


def along_label(img: np.ndarray, label: np.ndarray, eye: int) -> list[dict]:
    """A and E: one row per piece of the skeleton of a label."""
    rows = []
    if not label.any():
        return rows
    for piece in ap.pieces_of(ms.trace_paths(skeletonize(label), least=5)):
        row = dict(eye=eye, pixels=len(piece), stroke_px=ap.stroke_width_px(label, piece))
        m = ap.apparent(img, piece)
        if m is not None:
            row.update(width_um=m["width_um"], grey=m["grey"], contrast=m["contrast"], offset_px=m["offset_px"])
        rows.append(row)
    return rows


def real() -> None:
    datasets = harness_loaders()
    a_rows, b_rows, eyes = [], [], []
    start = time.time()
    samples = datasets.load("octa500_3m", "train")
    assert [s.sid for s in samples] == [str(i) for i in range(10301, 10441)], "the training part is eyes 10301 to 10440"
    for n, s in enumerate(samples):
        img = 255.0 * s.image.astype(float)
        label = s.target
        grown = ndi.binary_dilation(label, structure=np.ones((3, 3), bool))
        rows, info = along_picture(img, n, lambda piece: dict(marked_share=float(grown[piece[:, 0], piece[:, 1]].mean())))
        b_rows += rows
        mine = along_label(img, label, n)
        a_rows += mine
        eyes.append(dict(eye=n, sid=float(s.sid), V=info["V"], bed_grey=info["bed_grey"], label_fraction=float(label.mean()), label_pieces=len(mine),
                         label_pieces_measured=sum("width_um" in r for r in mine), picture_pieces=info["pieces"], **picture_level(img)))
        if n % 20 == 0:
            c.say(f"real: {n + 1} eyes, {time.time() - start:.0f} s")
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / "real_pieces.tmp.npz"
    np.savez_compressed(tmp, **{f"label_{k}": v for k, v in columns(a_rows).items()}, **{f"picture_{k}": v for k, v in columns(b_rows).items()}, **{f"eye_{k}": v for k, v in columns(eyes).items()})
    tmp.replace(OUT / "real_pieces.npz")
    c.say(f"real: {len(eyes)} eyes, {len(a_rows)} pieces of label skeleton, {len(b_rows)} pieces of picture centre lines, {time.time() - start:.0f} s")


def centre_line_pieces(geometry: dict, least_lumen_um: float = 9.0, pixels: int = c.PIXELS) -> list[np.ndarray]:
    """Ordered pixel paths, in pieces, along the true centre lines of the arteries and veins with a lumen of
    at least least_lumen_um (kept geometry of a rendered eye; picture coordinates as rendered)."""
    pick = (geometry["kind"] != 3) & (2.0 * geometry["radius_um"] >= least_lumen_um)
    ax, ay, bx, by = (geometry[k][pick].astype(float) for k in ("ax", "ay", "bx", "by"))
    lines = np.zeros((pixels, pixels), dtype=bool)
    steps = 8
    t = np.linspace(0.0, 1.0, steps + 1)[None, :]
    col = np.floor(ax[:, None] + t * (bx - ax)[:, None]).astype(int)
    row = np.floor(ay[:, None] + t * (by - ay)[:, None]).astype(int)
    ok = (row >= 0) & (row < pixels) & (col >= 0) & (col < pixels)
    lines[row[ok], col[ok]] = True
    return ap.pieces_of(ms.trace_paths(skeletonize(lines), least=5))


def read_geometry(design: str, seed: int) -> dict:
    with np.load(c.KEPT / design / f"e{seed}__geometry.npz") as g:
        return {k: g[k] for k in g.files}


def maps_of(geometry: dict) -> tuple[np.ndarray, np.ndarray]:
    """(lumen of the widest vessel over each pixel of the slab of both, um; share of the pixel over the lumen
    of an artery or vein)."""
    calibre = 0.5 * np.maximum(geometry["calibre_superficial_half_um"], geometry["calibre_deep_half_um"]).astype(float)
    large_lumen = np.maximum(geometry["lumen_large_superficial_255"], geometry["lumen_large_deep_255"]).astype(float) / 255.0
    return calibre, large_lumen


def stored(path: Path, seed: int) -> np.ndarray:
    """A stored picture or label put back as rendered (even seeds are stored mirrored)."""
    array = c.read_png(path)
    return array[:, ::-1] if c.mirrored(seed) else array


def sim(design: str, form: str, label_sets: dict) -> None:
    rows_c, rows_d, eyes = [], [], []
    rows_e: dict = {name: [] for name in label_sets}
    start = time.time()
    for seed in c.SEEDS:
        picture_path = c.set_dir(design, form, "inner") / "images" / f"{c.sample_id(seed, 0)}.png"
        if not ((c.KEPT / design / f"e{seed}__geometry.npz").exists() and picture_path.exists()):
            continue
        geometry = read_geometry(design, seed)
        picture = stored(picture_path, seed).astype(float)
        calibre, large_lumen = maps_of(geometry)

        near = ndi.maximum_filter(calibre, size=3)  # the widest lumen over a pixel or one of its eight neighbours

        def under(piece: np.ndarray) -> dict:
            lumen = calibre[piece[:, 0], piece[:, 1]]
            return dict(lumen_um=float(np.median(lumen)), lumen_near_um=float(np.median(near[piece[:, 0], piece[:, 1]])),
                        on_artery_or_vein=float(large_lumen[piece[:, 0], piece[:, 1]].mean()))

        rows, info = along_picture(picture, seed, under)
        rows_c += rows
        with np.load(c.KEPT / design / f"e{seed}__{form}.npz") as kept:
            noise_free = kept["noise_free_all"].astype(float)  # the renderer's noise-free signal of the slab of both; a wide vessel = 1
        for piece in centre_line_pieces(geometry):
            row = dict(eye=seed, pixels=len(piece), lumen_um=float(np.median(calibre[piece[:, 0], piece[:, 1]])))
            m = ap.apparent(picture, piece)
            if m is not None:
                row.update(width_um=m["width_um"], grey=m["grey"], contrast=m["contrast"])
            m = ap.apparent(200.0 * noise_free, piece)  # for comparison only: what the noise-free signal would say
            if m is not None:
                row.update(clean_width_um=m["width_um"], clean_signal=m["grey"] / 200.0)
            rows_d.append(row)
        fractions = {}
        for name, folder in label_sets.items():
            label = stored(c.HOME / folder / "labels" / "large" / f"{c.sample_id(seed, 0)}.png", seed) > 127
            fractions[f"label_fraction_{name}"] = float(label.mean())
            rows_e[name] += along_label(picture, label, seed)
        eyes.append(dict(eye=seed, V=info["V"], bed_grey=info["bed_grey"], picture_pieces=info["pieces"], **picture_level(picture), **fractions))
    OUT.mkdir(parents=True, exist_ok=True)
    arrays = {**{f"picture_{k}": v for k, v in columns(rows_c).items()}, **{f"line_{k}": v for k, v in columns(rows_d).items()}, **{f"eye_{k}": v for k, v in columns(eyes).items()}}
    for name, rows in rows_e.items():
        arrays.update({f"label_{name}_{k}": v for k, v in columns(rows).items()})
    tmp = OUT / f"sim_{design}_{form}.tmp.npz"
    np.savez_compressed(tmp, **arrays)
    tmp.replace(OUT / f"sim_{design}_{form}.npz")
    c.say(f"sim {design} {form}: {len(eyes)} eyes, {len(rows_c)} pieces of picture centre lines, {len(rows_d)} pieces of true centre lines, "
          f"{ {k: len(v) for k, v in rows_e.items()} } pieces of label skeleton, {time.time() - start:.0f} s")


def add_label(design: str, form: str, name: str, folder: str) -> None:
    """E for one more label of the same pictures, added to the file that sim() wrote (C and D are kept)."""
    path = OUT / f"sim_{design}_{form}.npz"
    with np.load(path) as d:
        arrays = {k: d[k] for k in d.files if not k.startswith(f"label_{name}_") and k != f"eye_label_fraction_{name}"}
    rows, fractions = [], []
    start = time.time()
    for seed in arrays["eye_eye"].astype(int):
        sample = c.sample_id(int(seed), 0)
        picture = stored(c.set_dir(design, form, "inner") / "images" / f"{sample}.png", int(seed)).astype(float)
        label = stored(c.HOME / folder / "labels" / "large" / f"{sample}.png", int(seed)) > 127
        fractions.append(float(label.mean()))
        rows += along_label(picture, label, int(seed))
    arrays[f"eye_label_fraction_{name}"] = np.array(fractions)
    arrays.update({f"label_{name}_{k}": v for k, v in columns(rows).items()})
    tmp = OUT / f"sim_{design}_{form}.tmp.npz"
    np.savez_compressed(tmp, **arrays)
    tmp.replace(path)
    c.say(f"sim {design} {form}: label {name} of {folder}: {len(rows)} pieces of label skeleton, {time.time() - start:.0f} s")


def main() -> None:
    if sys.argv[1] == "add-label":
        name, folder = sys.argv[4].split("=")
        add_label(sys.argv[2], sys.argv[3], name, folder)
    elif sys.argv[1] == "real":
        real()
    elif sys.argv[1] == "sim":
        design, form = sys.argv[2], sys.argv[3]
        label_sets = {"pilot": c.set_name(design, form, "inner")}
        for item in sys.argv[4:]:
            name, folder = item.split("=")
            label_sets[name] = folder
        sim(design, form, label_sets)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
