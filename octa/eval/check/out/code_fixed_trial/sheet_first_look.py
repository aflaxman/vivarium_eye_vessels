"""First look at the data: grids of image and label side by side.

Run with python -I. Sheets that show a ROSE image go to restricted/_sheets/eval/ and nowhere else.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

OCTA = Path(
    "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa"
)


def grey(p: Path) -> np.ndarray:
    im = Image.open(p)
    if im.mode in ("RGBA", "RGB", "P", "LA"):
        im = im.convert("L")
    a = np.asarray(im)
    if a.dtype == bool:
        a = a.astype(np.uint8) * 255
    return a.astype(np.uint8)


def grid(rows: list[list[np.ndarray]], scale: int = 1, pad: int = 4) -> Image.Image:
    h = max(a.shape[0] for r in rows for a in r) * scale
    w = max(a.shape[1] for r in rows for a in r) * scale
    out = np.full((len(rows) * (h + pad) + pad, max(len(r) for r in rows) * (w + pad) + pad), 90, np.uint8)
    for i, r in enumerate(rows):
        for j, a in enumerate(r):
            b = np.kron(a, np.ones((scale, scale), np.uint8))
            y, x = pad + i * (h + pad), pad + j * (w + pad)
            out[y : y + b.shape[0], x : x + b.shape[1]] = b
    return Image.fromarray(out)


def main() -> None:
    r = OCTA / "restricted/rose/unpacked/ROSE/ROSE-1"
    out_r = OCTA / "restricted/_sheets/eval"
    rows = []
    for n in ("01", "02"):
        rows.append(
            [grey(r / "SVC/train/img" / f"{n}.tif"), grey(r / "SVC/train/thick_gt" / f"{n}.tif"),
             grey(r / "SVC/train/thin_gt" / f"{n}.tif"), grey(r / "SVC/train/gt" / f"{n}.tif")]
        )
    grid(rows, scale=2).save(out_r / "first_look_rose1_svc.png")
    rows = []
    for n in ("01", "02"):
        rows.append(
            [grey(r / "DVC/train/img" / f"{n}.tif"), grey(r / "DVC/train/gt" / f"{n}.tif"),
             grey(r / "SVC_DVC/train/img" / f"{n}.png"), grey(r / "SVC_DVC/train/gt" / f"{n}.tif")]
        )
    grid(rows, scale=2).save(out_r / "first_look_rose1_dvc_svcdvc.png")

    out = OCTA / "eval/sheets"
    f = OCTA / "research/repos/octa-frnet/dataset/OCTA500_3M/train"
    rows = [[grey(f / "image" / f"{n}.bmp"), grey(f / "label" / f"{n}.bmp")] for n in (10301, 10302)]
    grid([rows[0] + rows[1]], scale=2).save(out / "first_look_octa500_3m.png")
    k = OCTA / "data/kreitner_synthetic/raw/OCTA-seg/datasets"
    ids = sorted(p.stem for p in (k / "labels").iterdir())[:2]
    rows = []
    for i in ids:
        lab = np.asarray(Image.open(k / "labels" / f"{i}.png")).astype(np.uint8) * 255
        lab304 = (lab.reshape(304, 4, 304, 4).mean(axis=(1, 3))).astype(np.uint8)
        rows.append([grey(k / "images" / f"G_{i}.png"), lab304])
    grid([rows[0] + rows[1]], scale=2).save(out / "first_look_kreitner.png")
    g = OCTA / "data/giarratano_edinburgh/unpacked"
    rows = []
    for a in ((1, 2, 3, 4, 5, 10), (27, 28, 29, 30, 46, 47)):
        rows.append([grey(g / "original_images" / f"{i}.tif") for i in a])
        rows.append([grey(g / "segmented_images" / f"{i}.png") for i in a])
    grid(rows, scale=3).save(out / "first_look_giarratano.png")


if __name__ == "__main__":
    main()
