"""Check 5 (look): simulated pictures of each instrument and design beside real ones, same magnification.

    EVAL_PY -I -B 10_sheets_beside_real.py

Real pictures come through the harness's loaders, TRAINING parts only. What is written where:
  check/sheets/look_giarratano.png   real Giarratano regions (open data) beside simulated regions of
                                     91 x 91 px, grey as stored and, below, standardised per region as
                                     the harness standardises a Giarratano window
  check/sheets/look_octa500.png      real OCTA-500 pictures (the open copy) with their large-vessel label
                                     beside simulated superficial pictures with labels/large
  restricted/_sheets/pilot/check_rose_svc.png   RESTRICTED: two ROSE-1 superficial pictures beside the
                                     six simulated combinations, grey as stored
  restricted/_sheets/pilot/check_rose_dvc.png   RESTRICTED: two ROSE-1 deep pictures with their label
                                     beside simulated deep pictures with theirs
No ROSE picture or label is written anywhere else.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from scipy import ndimage as ndi  # noqa: E402

import checklib as cl  # noqa: E402

sys.path.insert(0, str(cl.EVAL_CODE))
import datasets  # noqa: E402

SAMPLE = "e6012_a0"  # an ordinary acquisition of both instruments (no motion event in the thin-volume one)
SAMPLE_2 = "e6023_a2"
YELLOW, CYAN = (255, 255, 0), (0, 220, 255)


def rgb(grey: np.ndarray) -> np.ndarray:
    return np.repeat(np.clip(grey, 0, 255)[..., None], 3, axis=2).astype(float)


def standardised(grey: np.ndarray) -> np.ndarray:
    z = (grey - grey.mean()) / (grey.std() or 1.0)
    return np.clip(127.5 + z * 51.0, 0, 255)  # +-2.5 sd over the grey range


def tint(base: np.ndarray, mask: np.ndarray, colour, alpha: float) -> np.ndarray:
    out = base.copy()
    out[mask] = (1 - alpha) * out[mask] + alpha * np.array(colour, float)
    return out


def sheet(rows: list[list[tuple[str, np.ndarray]]], title: str, path: Path, zoom: int) -> None:
    side = max(p.shape[0] for row in rows for _, p in row) * zoom
    columns = max(len(r) for r in rows)
    pad, head, cap = 6, 40, 18
    canvas = Image.new("RGB", (columns * (side + pad) + pad, head + len(rows) * (side + cap + pad) + pad), (20, 20, 20))
    pen = ImageDraw.Draw(canvas)
    for k, line in enumerate(title.split("\n")):
        pen.text((pad, 4 + 16 * k), line, fill=(255, 255, 255))
    for i, row in enumerate(rows):
        for j, (caption, panel) in enumerate(row):
            x, y = pad + j * (side + pad), head + i * (side + cap + pad)
            pen.text((x, y), caption, fill=(230, 230, 230))
            picture = Image.fromarray(np.clip(panel, 0, 255).astype(np.uint8)).resize((panel.shape[1] * zoom, panel.shape[0] * zoom), Image.NEAREST)
            canvas.paste(picture, (x, y + cap))
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(path, format="PNG", optimize=True)
    print(path, canvas.size, flush=True)


def tile(picture: np.ndarray, where: str) -> np.ndarray:
    r0 = (cl.PIXELS - 91) // 2
    c0 = r0 if where == "fovea" else r0 + 91
    return picture[r0:r0 + 91, c0:c0 + 91]


def giarratano() -> None:
    real = datasets.load("giarratano", "train")
    # regions that hold the zone: the largest disc without label is large
    free = [float(ndi.distance_transform_edt(~s.target).max()) for s in real]
    order = np.argsort(free)
    with_zone = [real[i] for i in order[-3:]]
    beside = [real[i] for i in order[:3]]
    real_row = [(f"REAL Giarratano {s.sid} (mean grey {255 * s.image.mean():.0f})", 255.0 * s.image) for s in with_zone + beside]
    rows_raw = [[(c, rgb(p)) for c, p in real_row]]
    rows_std = [[(c.split(" (")[0] + ", standardised", rgb(standardised(p))) for c, p in real_row]]
    for instrument, word in (("physics", "thin volume"), ("export", "picture plane")):
        raw, std = [], []
        for where in ("fovea", "beside"):
            for network in ("mesh", "units", "growth"):
                picture = tile(cl.image(f"{network}_{instrument}_svc", SAMPLE), where)
                raw.append((f"{network}, {word}, {where} (mean grey {picture.mean():.0f})", rgb(picture)))
                std.append((f"{network}, {word}, {where}, standardised", rgb(standardised(picture))))
        rows_raw.append(raw)
        rows_std.append(std)
    sheet(rows_raw + rows_std, "Real Giarratano regions (training part; three with the avascular zone, three beside it) and simulated regions of 91 x 91 px, " + SAMPLE + ".\n"
          "Rows 1-3: grey as stored. Rows 4-6: each region standardised (mean 0, sd 1; +-2.5 sd shown), as the harness standardises a window of this test.",
          cl.SHEETS / "look_giarratano.png", 4)


def octa500() -> None:
    real = datasets.load("octa500_3m", "train")
    rows = [[], []]
    for s in (real[5], real[77]):
        picture = 255.0 * s.image
        rows[0].append((f"REAL OCTA-500 {s.sid} (ILM-OPL; mean grey {picture.mean():.0f})", rgb(picture)))
        rows[0].append((f"its large-vessel label, {s.target.mean():.3f}", tint(rgb(picture), s.target, CYAN, 0.55)))
    for network, instrument in (("mesh", "physics"), ("mesh", "export")):
        name = f"{network}_{instrument}_svc"
        picture = cl.image(name, SAMPLE)
        large = cl.label(name, "large", SAMPLE)
        rows[1].append((f"{name} {SAMPLE} (superficial; mean grey {picture.mean():.0f})", rgb(picture)))
        rows[1].append((f"labels/large, {large.mean():.3f}", tint(rgb(picture), large, CYAN, 0.55)))
    sheet(rows, "Real OCTA-500 3 mm pictures (training part) with their large-vessel label, and simulated superficial pictures with labels/large. Grey as stored.",
          cl.SHEETS / "look_octa500.png", 2)


def rose() -> None:
    svc = datasets.load("rose1_svc", "train")
    dvc = datasets.load("rose1_dvc", "train")
    rows = [[(f"REAL ROSE-1 superficial {s.sid} (mean grey {255 * s.image.mean():.0f})", rgb(255.0 * s.image)) for s in (svc[4], svc[16])]]
    rows[0] += [(f"{n}_{i}_svc {SAMPLE_2} (mean grey {cl.image(f'{n}_{i}_svc', SAMPLE_2).mean():.0f})", rgb(cl.image(f"{n}_{i}_svc", SAMPLE_2))) for n, i in (("mesh", "physics"), ("mesh", "export"))]
    rows.append([(f"{n}_{i}_svc {SAMPLE} (mean grey {cl.image(f'{n}_{i}_svc', SAMPLE).mean():.0f})", rgb(cl.image(f"{n}_{i}_svc", SAMPLE))) for n, i in
                 (("mesh", "physics"), ("units", "physics"), ("growth", "physics"), ("trees", "physics"))])
    rows.append([(f"{n}_{i}_svc {SAMPLE} (mean grey {cl.image(f'{n}_{i}_svc', SAMPLE).mean():.0f})", rgb(cl.image(f"{n}_{i}_svc", SAMPLE))) for n, i in
                 (("mesh", "export"), ("units", "export"), ("growth", "export"), ("trees", "export"))])
    sheet(rows, "RESTRICTED (ROSE-1, academic use only; not to leave this folder). Two real ROSE-1 superficial pictures (training folder) beside simulated superficial pictures. Grey as stored.",
          cl.RESTRICTED_SHEETS / "check_rose_svc.png", 2)

    rows = [[]]
    for s in (dvc[4], dvc[16]):
        picture = 255.0 * s.image
        rows[0].append((f"REAL ROSE-1 deep {s.sid} (mean grey {picture.mean():.0f})", rgb(picture)))
        rows[0].append((f"its label (lines), {s.centre.mean():.4f}", tint(rgb(picture), s.centre, YELLOW, 0.9)))
    for instrument in ("physics", "export"):
        row = []
        for network in ("mesh", "growth"):
            name = f"{network}_{instrument}_dvc"
            picture = cl.image(name, SAMPLE)
            lines = cl.label(name, "thin", SAMPLE)
            row.append((f"{name} {SAMPLE} (mean grey {picture.mean():.0f})", rgb(picture)))
            row.append((f"labels/thin, {lines.mean():.4f}", tint(rgb(picture), lines, YELLOW, 0.9)))
        rows.append(row)
    sheet(rows, "RESTRICTED (ROSE-1, academic use only; not to leave this folder). Two real ROSE-1 deep pictures (training folder) with their label, and simulated deep pictures with labels/thin. Grey as stored.",
          cl.RESTRICTED_SHEETS / "check_rose_dvc.png", 2)


if __name__ == "__main__":
    giarratano()
    octa500()
    rose()
