"""Tests of orient.py on synthetic pictures whose answer is known.

Pictures: lines along rows in the upper half and along columns in the lower half, 12 px apart, Gaussian
profile across (sigma 0.85 px: 2 px at half height), peak 150, a third wide bright bar for the white level.
A factor multiplies every pixel of a line:
  white     independent per pixel (log-normal, CV 0.3)
  across    one factor per place along the line, the same across its width
  moment    one factor per line and ROW of the picture (what belongs to the moment of a B-scan when the
            B-scans are the rows): lines along columns bead and the bead reaches across; lines along rows
            do not bead along their length at all
  dips      a factor of 0.3 with probability 0.1 (else 1), across the line or per pixel

    python test_orient.py     prints every check and writes out/test_orient.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import orient  # noqa: E402

CHECKS = []


def check(name: str, value: float, expected: float, tolerance: float) -> None:
    ok = bool(abs(value - expected) <= tolerance)
    CHECKS.append({"check": name, "value": float(value), "expected": expected, "tolerance": tolerance, "ok": ok})
    print(f"{'ok  ' if ok else 'FAIL'} {name}: {value:.3f} (expected {expected} +- {tolerance})")


def picture(kind: str, seed: int = 1, size: int = 240) -> np.ndarray:
    rng = np.random.default_rng(seed)
    sd = np.sqrt(np.log(1.0 + 0.3**2))
    img = np.zeros((size, size))
    rr, cc = np.indices((size, size), dtype=float)
    half = size // 2
    for horizontal in (True, False):
        for k, pos in enumerate(np.arange(8.0, half - 8.0, 12.0)):
            if horizontal:
                across, along, inside = rr - pos, cc, (rr < half - 4)
            else:
                across, along, inside = cc - pos, rr - half, (rr >= half + 4)
            profile = 150.0 * np.exp(-0.5 * (across / 0.85) ** 2) * inside * (np.abs(across) <= 3)
            along_i = np.clip(along.astype(int), 0, size - 1)
            if kind == "white":
                factor = np.exp(sd * rng.standard_normal((size, size)) - 0.5 * sd * sd)
            elif kind == "across":
                factor = np.exp(sd * rng.standard_normal(size) - 0.5 * sd * sd)[along_i]
            elif kind == "moment":
                factor = np.exp(sd * rng.standard_normal(size) - 0.5 * sd * sd)[rr.astype(int)]
            elif kind == "dips_across":
                factor = np.where(rng.random(size) < 0.1, 0.3, 1.0)[along_i]
            elif kind == "dips_pixel":
                factor = np.where(rng.random((size, size)) < 0.1, 0.3, 1.0)
            else:
                factor = np.ones((size, size))
            img = np.maximum(img, profile * factor)
    img[:, -6:] = 200.0  # a wide bright bar: the white level
    return img


def main() -> None:
    region = np.ones((240, 240), dtype=bool)
    region[:, -12:] = False
    w = 150.0
    m = orient.measure(picture("plain"), 10.0, region, w)
    check("plain lines: pieces along rows found", m["row_pieces"] > 30, 1, 0)
    check("plain lines: pieces along columns found", m["col_pieces"] > 30, 1, 0)
    check("plain lines: no beading (rows)", m.get("row_raw_bead_cv", 0.0), 0.0, 0.01)
    m = orient.measure(picture("white"), 10.0, region, w)
    for cls in ("row", "col"):
        check(f"white per pixel, {cls}: beading of the picture as it is", m[f"{cls}_raw_bead_cv"], 0.3 * np.sqrt(8.0 / 9.0), 0.03)
        check(f"white per pixel, {cls}: nothing reaches across (the crest follows the brighter pixel: a small negative value)", m[f"{cls}_across_r"], 0.0, 0.1)
    check("white per pixel: rows and columns bead alike", m["row_raw_bead_cv"] / m["col_raw_bead_cv"], 1.0, 0.08)
    m = orient.measure(picture("across"), 10.0, region, w)
    for cls in ("row", "col"):
        check(f"factor across the line, {cls}: reaches across", m[f"{cls}_across_r"], 1.0, 0.03)
        check(f"factor across the line, {cls}: side fluctuates as the centre does (relative)", m[f"{cls}_side_over_centre"], np.exp(-0.5 / 0.85**2), 0.05)
    m = orient.measure(picture("moment"), 10.0, region, w)
    check("moment of a row, lines along columns: bead", m["col_raw_bead_cv"], 0.3 * np.sqrt(8.0 / 9.0), 0.03)
    check("moment of a row, lines along columns: reaches across", m["col_across_r"], 1.0, 0.03)
    check("moment of a row, lines along rows: no bead along the line", m.get("row_raw_bead_cv", 0.0), 0.0, 0.03)
    m = orient.measure(picture("dips_across"), 10.0, region, w)
    for cls in ("row", "col"):
        check(f"dips across, {cls}: share of dips", m[f"{cls}_dip_share"], 0.1, 0.025)
        check(f"dips across, {cls}: they reach across", m[f"{cls}_dip_across"], 1.0, 0.03)
    m = orient.measure(picture("dips_pixel"), 10.0, region, w)
    for cls in ("row", "col"):
        check(f"dips per pixel, {cls}: share of dips", m[f"{cls}_dip_share"], 0.1, 0.025)
        check(f"dips per pixel, {cls}: they do not reach across", m[f"{cls}_dip_across"], 0.01, 0.03)
    out = Path(__file__).resolve().parent.parent / "out" / "test_orient.json"
    out.write_text(json.dumps(CHECKS, indent=1))
    bad = [c for c in CHECKS if not c["ok"]]
    print(f"{len(CHECKS) - len(bad)} of {len(CHECKS)} checks pass")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
