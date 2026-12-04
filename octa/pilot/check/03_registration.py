"""Check 1 (registration): where does every stored label lie on its stored picture?

    /opt/vev/bin/python -I -B 03_registration.py [SET ...]

For every set, label and sample, from the stored files alone:

  whole pixels   mean grey of the picture under the label moved by (rows, columns) in -3..3; the move
                 with the highest mean is where the label would have to go to lie on the picture
  fraction       the same on a grid of fractions of a pixel (-0.9 .. 0.9 in steps of 0.3 on both axes;
                 the picture is resampled with a cubic spline), and the top of a quadratic surface
                 fitted to the 49 means. Both axes are fitted together, because a label of few
                 vessels that run one way cannot tell a move along them from none (00_selftest.py).
                 Positive: the picture's content lies below / right of the label.
  mirror         mean grey under the label on the picture as stored and on the picture flipped left
                 to right (in units of the picture's standard deviation above its mean): a label that
                 was not mirrored with its picture would score as high on the flipped one
  bands          the picture is cut into 18 bands of 16 rows and 18 bands of 16 columns; in each band
                 the whole-pixel move with the highest mean along both axes. Counts the bands in
                 which a label lies a pixel or more beside what the picture shows there (displaced
                 scan lines of one of two merged volumes do this).

Writes out/registration/<set>.json (one per set; a set whose file exists is skipped) and prints one
line per set and label.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
from scipy import ndimage  # noqa: E402

import checklib as cl  # noqa: E402

M = 4  # margin left out so that a moved label never leaves the picture
WHOLE = range(-3, 4)
FRACTIONS = (-0.9, -0.6, -0.3, 0.0, 0.3, 0.6, 0.9)
BAND = 16


def under(picture: np.ndarray, lab: np.ndarray, dr: int, dc: int) -> float:
    """Mean grey under the label moved by (dr, dc): label pixel (r, c) reads picture (r + dr, c + dc)."""
    n = picture.shape[0]
    return float(picture[M + dr:n - M + dr, M + dc:n - M + dc][lab[M:n - M, M:n - M]].mean())


def resampled(picture: np.ndarray) -> dict[tuple[float, float], np.ndarray]:
    """The picture read at (r + sr, c + sc) for every pair of fractions, margin cut off."""
    return {(sr, sc): ndimage.shift(picture, (-sr, -sc), order=3, mode="nearest")[M:-M, M:-M] for sr in FRACTIONS for sc in FRACTIONS}


def surface_top(values: dict[tuple[float, float], float]) -> tuple[float, float]:
    """Top of the quadratic surface a + b r + c s + d r^2 + e s^2 + g r s fitted to the means (least squares)."""
    keys = list(values)
    r, s = np.array([k[0] for k in keys]), np.array([k[1] for k in keys])
    design = np.column_stack([np.ones_like(r), r, s, r * r, s * s, r * s])
    _, b, c, d, e, g = np.linalg.lstsq(design, np.array([values[k] for k in keys]), rcond=None)[0]
    hessian = np.array([[2 * d, g], [g, 2 * e]])
    if not (np.linalg.eigvalsh(hessian) < 0).all():
        return float("nan"), float("nan")  # no top inside: the label does not sit on a ridge of the picture
    top = -np.linalg.solve(hessian, np.array([b, c]))
    return float(top[0]), float(top[1])


def fraction_of(shifted: dict[tuple[float, float], np.ndarray], inner: np.ndarray) -> tuple[float, float]:
    return surface_top({k: float(v[inner].mean()) for k, v in shifted.items()})


def band_moves(picture: np.ndarray, lab: np.ndarray, axis: int) -> list[tuple[int, int, int]]:
    """Per band of BAND lines along `axis` (0: bands of rows): (pixels of label, best move in rows, best move in columns)."""
    n = picture.shape[0]
    out = []
    for start in range(M, n - M - BAND + 1, BAND):
        sel = np.zeros((n, n), bool)
        if axis == 0:
            sel[start:start + BAND, M:n - M] = True
        else:
            sel[M:n - M, start:start + BAND] = True
        part = lab & sel
        count = int(part.sum())
        if count < 40:
            out.append((count, 0, 0))
            continue
        rr, cc = np.nonzero(part)
        best = []
        for ax in (0, 1):
            means = [picture[rr + (d if ax == 0 else 0), cc + (d if ax == 1 else 0)].mean() for d in WHOLE]
            best.append(int(list(WHOLE)[int(np.argmax(means))]))
        out.append((count, best[0], best[1]))
    return out


def measure(name: str) -> dict:
    rows = []
    for sample in cl.ids(name):
        picture = cl.image(name, sample)
        sd = float(picture.std()) or 1.0
        base = float(picture[M:-M, M:-M].mean())
        flipped = picture[:, ::-1]
        shifted = resampled(picture)
        for kind in cl.labels_of(name):
            lab = cl.label(name, kind, sample)
            inner = lab[M:-M, M:-M]
            row = dict(sample=sample, seed=cl.seed_of(sample), label=kind, pixels=int(lab.sum()))
            if inner.sum() < 50:
                row["empty"] = True
                rows.append(row)
                continue
            grid = {(dr, dc): under(picture, lab, dr, dc) for dr in WHOLE for dc in WHOLE}
            best = max(grid, key=grid.get)
            ring = float(np.mean([v for (dr, dc), v in grid.items() if max(abs(dr), abs(dc)) == 3]))
            fine_rows, fine_columns = fraction_of(shifted, inner)
            bands_r = band_moves(picture, lab, 0)
            bands_c = band_moves(picture, lab, 1)
            used_r = [b for b in bands_r if b[0] >= 40]
            used_c = [b for b in bands_c if b[0] >= 40]
            row.update(
                whole_best_rows=best[0], whole_best_columns=best[1],
                at_zero=(grid[(0, 0)] - base) / sd, at_three=(ring - base) / sd, on_flipped=(under(flipped, lab, 0, 0) - base) / sd,
                fine_rows=fine_rows, fine_columns=fine_columns,
                bands_of_rows=len(used_r), bands_of_rows_off=sum(1 for b in used_r if b[1] != 0 or b[2] != 0),
                bands_of_columns=len(used_c), bands_of_columns_off=sum(1 for b in used_c if b[1] != 0 or b[2] != 0),
                band_moves_rows=[(b[1], b[2]) for b in bands_r], band_moves_columns=[(b[1], b[2]) for b in bands_c],
            )
            rows.append(row)
    return dict(set=name, rows=rows)


def summary(result: dict) -> list[str]:
    lines = []
    name = result["set"]
    for kind in cl.labels_of(name):
        rows = [r for r in result["rows"] if r["label"] == kind and not r.get("empty")]
        if not rows:
            lines.append(f"{name:26s} {kind:6s} every label empty")
            continue

        def med(key: str, pick=lambda r: True) -> float:
            values = [r[key] for r in rows if pick(r) and r[key] == r[key]]
            return float(np.median(values)) if values else float("nan")

        def spread(key: str) -> float:
            values = [r[key] for r in rows if r[key] == r[key]]
            return float(np.percentile(values, 95) - np.percentile(values, 5)) / 2 if values else float("nan")

        odd, even = (lambda r: r["seed"] % 2 == 1), (lambda r: r["seed"] % 2 == 0)
        off = [r["sample"] for r in rows if (r["whole_best_rows"], r["whole_best_columns"]) != (0, 0)]
        flipped_wins = sum(1 for r in rows if r["on_flipped"] >= r["at_zero"])
        bands = sum(r["bands_of_rows"] + r["bands_of_columns"] for r in rows)
        bands_off = sum(r["bands_of_rows_off"] + r["bands_of_columns_off"] for r in rows)
        pictures_with_band_off = sum(1 for r in rows if r["bands_of_rows_off"] + r["bands_of_columns_off"] > 0)
        lines.append(
            f"{name:26s} {kind:6s} n {len(rows):3d} whole-pixel best not (0,0): {len(off):3d} | "
            f"rows {med('fine_rows'):+.2f} (odd seeds {med('fine_rows', odd):+.2f}, even {med('fine_rows', even):+.2f}, half 5-95 % range {spread('fine_rows'):.2f}) "
            f"columns {med('fine_columns'):+.2f} (odd {med('fine_columns', odd):+.2f}, even {med('fine_columns', even):+.2f}, {spread('fine_columns'):.2f}) | "
            f"under label {med('at_zero'):+.2f} sd, moved 3 px {med('at_three'):+.2f}, flipped {med('on_flipped'):+.2f} (flipped wins in {flipped_wins}) | "
            f"bands off {bands_off}/{bands} in {pictures_with_band_off} pictures"
        )
    return lines


def main() -> None:
    names = sys.argv[1:] or cl.set_names()
    out_dir = cl.OUT / "registration"
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in names:
        path = out_dir / f"{name}.json"
        if path.exists():
            result = json.loads(path.read_text())
        else:
            start = time.time()
            result = measure(name)
            result["seconds"] = round(time.time() - start, 1)
            cl.write_json(path, result)
        for line in summary(result):
            print(line, flush=True)


if __name__ == "__main__":
    main()
