"""Known answers for the measures of the check, before they are trusted on the sets.

    /opt/vev/bin/python -I -B 00_selftest.py

(1) registration: a picture is made from a stored label by blurring and moving it by a known amount,
    with noise; 03_registration must return that amount with its sign (positive: the picture's content
    lies below / right of the label): to 0.06 px for moves up to 0.4 px, as at least 0.45 px for a move
    of half a pixel, and as the whole-pixel best for moves of whole pixels; for strokes and for lines.
(2) a label mirrored without its picture must be found by the mirror score.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
from scipy import ndimage  # noqa: E402

import checklib as cl  # noqa: E402

spec = importlib.util.spec_from_file_location("registration", Path(__file__).resolve().parent / "03_registration.py")
reg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reg)


def recover(lab: np.ndarray, moved_rows: float, moved_columns: float, noise: float = 0.0) -> tuple:
    rng = np.random.default_rng(1)
    picture = ndimage.gaussian_filter(lab.astype(float), 1.0) * 200.0
    picture = ndimage.shift(picture, (moved_rows, moved_columns), order=3, mode="nearest")  # content moves down / right
    picture = picture + noise * rng.standard_normal(picture.shape)
    grid = {(dr, dc): reg.under(picture, lab, dr, dc) for dr in reg.WHOLE for dc in reg.WHOLE}
    best = max(grid, key=grid.get)
    fr, fc = reg.fraction_of(reg.resampled(picture), lab[reg.M:-reg.M, reg.M:-reg.M])
    return best, fr, fc


def main() -> None:
    ok = True
    for name, kind in (("mesh_physics_svc", "all"), ("mesh_physics_svc", "large"), ("mesh_physics_svc", "thin"), ("mesh_export_dvc", "thin")):
        lab = cl.label(name, kind, "e6001_a0")
        for moved in ((0.0, 0.0), (0.3, -0.4), (-0.5, 0.5), (0.1, 0.1), (0.0, 0.2), (-0.15, 0.0), (1.0, 0.0), (0.0, -2.0)):
            best, fr, fc = recover(lab, *moved, noise=20.0)
            big = max(abs(moved[0]), abs(moved[1]))
            # up to 0.4 px the fraction must be right to 0.06 px; a half pixel must show as at least 0.45 px (the fit
            # overshoots there, its window being centred on no move); a whole pixel is the whole-pixel test's to find
            good = (abs(fr - moved[0]) < 0.06 and abs(fc - moved[1]) < 0.06) if big <= 0.4 else ((abs(fr) >= 0.45 and abs(fc) >= 0.45) if big <= 0.5 else True)
            good_whole = best == (int(round(moved[0])), int(round(moved[1]))) if all(abs(m - round(m)) < 0.2 for m in moved) else True
            ok &= good and good_whole
            print(f"{name} {kind:5s} picture moved by rows {moved[0]:+.1f} columns {moved[1]:+.1f}: whole-pixel best {best}, fraction rows {fr:+.2f} columns {fc:+.2f}  {'ok' if good and good_whole else 'WRONG'}")
    # mirror: the picture is made from the label; the label is then flipped alone
    lab = cl.label("mesh_physics_svc", "all", "e6001_a0")
    picture = ndimage.gaussian_filter(lab.astype(float), 1.0) * 200.0
    sd, base = picture.std(), picture[reg.M:-reg.M, reg.M:-reg.M].mean()
    together = (reg.under(picture, lab, 0, 0) - base) / sd
    alone = (reg.under(picture, lab[:, ::-1], 0, 0) - base) / sd
    good = together > 2 * alone
    ok &= good
    print(f"mirror: label on its picture {together:+.2f} sd, label flipped alone {alone:+.2f} sd  {'ok' if good else 'WRONG'}")
    print("SELFTEST", "PASSED" if ok else "FAILED")


if __name__ == "__main__":
    main()
