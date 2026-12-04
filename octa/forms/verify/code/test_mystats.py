"""Planted answers for mystats.measure: pictures drawn here with known width, beading, brightness, free ends
and closed cells (no code of the colleagues, no renderer).  -> out/planted_mystats.json"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mystats as S  # noqa: E402

UM = 10.0
SUB = 4


def draw(shape: tuple, segments: list, fwhm_um: float, floor: float = 0.0, modulation=None) -> np.ndarray:
    """Segments (r0, c0, r1, c1, amplitude) in pixel units with a Gaussian profile across, drawn on a grid SUB
    times finer and averaged over the pixels (the largest of the segments at every place)."""
    fine = (shape[0] * SUB, shape[1] * SUB)
    rows, cols = (np.indices(fine, dtype=float) + 0.5) / SUB - 0.5
    sigma = fwhm_um / UM / 2.3548
    out = np.zeros(fine)
    for r0, c0, r1, c1, amp in segments:
        d = np.array([r1 - r0, c1 - c0], dtype=float)
        length = float(np.hypot(*d))
        u = d / length
        along = (rows - r0) * u[0] + (cols - c0) * u[1]
        across = -(rows - r0) * u[1] + (cols - c0) * u[0]
        inside = (along >= 0) & (along <= length)
        a = amp * (modulation(along) if modulation is not None else 1.0)
        out = np.maximum(out, np.where(inside, a * np.exp(-0.5 * (across / sigma) ** 2), 0.0))
    out = out.reshape(shape[0], SUB, shape[1], SUB).mean(axis=(1, 3))
    return out + floor


def main() -> None:
    report: dict = {"um": UM}
    shape = (91, 91)
    # 1. width: lines along rows, along columns and oblique, 8 px apart
    width = {}
    for fwhm in (15.0, 20.0, 25.0, 30.0):
        segs = [(r, 2, r, 88, 150.0) for r in range(10, 45, 8)] + [(48, c, 88, c, 150.0) for c in range(10, 45, 8)] + [(48 + k, 50, 88, 90 - k - 2, 150.0) for k in (0, 12, 24)]
        m = S.measure(draw(shape, segs, fwhm, floor=5.0), UM)
        sigma = fwhm / UM / 2.3548
        held = 2.3548 * np.sqrt(sigma**2 + 1.0 / 12.0) * UM  # the Gaussian after the pixel has averaged it
        seen = 2.3548 * np.sqrt(sigma**2 + 1.0 / 12.0 + S.LIGHT_PX**2) * UM  # after the measure's own light smoothing
        width[str(fwhm)] = {"planted_um": fwhm, "in_the_picture_um": float(held), "expected_from_the_measure_um": float(seen), "returned_um": m["ridge_fwhm_um"]}
    report["width"] = width
    # 2. beading: lines along rows whose brightness swings with a period of 6 px
    beading = {}
    for c in (0.0, 0.1, 0.2, 0.3):
        segs = [(r, 2, r, 88, 150.0) for r in range(8, 88, 8)]
        m = S.measure(draw(shape, segs, 20.0, floor=5.0, modulation=lambda s, c=c: 1.0 + c * np.sin(2 * np.pi * s / 6.0)), UM)
        run_gain = np.sin(np.pi * S.RUN / 6.0) / (S.RUN * np.sin(np.pi / 6.0))
        pixel = np.sin(np.pi / 6.0) / (np.pi / 6.0)
        light = np.exp(-2 * np.pi**2 * S.LIGHT_PX**2 / 36.0)
        beading[str(c)] = {"planted_swing": c, "expected": float(c * (1 - run_gain) / np.sqrt(2.0) * pixel * light), "returned": m["beading"], "r1_expected": float(np.cos(2 * np.pi / 6.0)), "r1_returned": m["bead_r1"]}
    report["beading"] = beading
    # 3. brightness over W and over V*: a scan with a wide bar (60 um, grey 200) and lines of 30 um in the ring
    big = (300, 300)
    bright = {}
    for amp in (60.0, 100.0, 140.0):
        segs = [(r, 20, r, 280, amp) for r in list(range(30, 140, 10)) + list(range(165, 280, 10))]
        img = draw(big, segs, 30.0, floor=5.0)
        bar = np.zeros(big)
        bar[:, 222:228] = 200.0  # 60 um wide, crossing the ring
        bar[:, 60:66] = 200.0
        img = np.maximum(img, ndi.gaussian_filter(bar, 0.6))
        m = S.measure(img, UM, whole=True)
        sigma = 30.0 / UM / 2.3548
        peak = amp * np.sqrt(sigma**2 / (sigma**2 + 1.0 / 12.0 + S.LIGHT_PX**2)) + 5.0
        bright[str(amp)] = {"planted_line_grey": float(peak), "planted_bar_grey": 200.0, "W": m["W"], "V_star": m["V_star"], "expected_over_bar": float(peak / 200.0), "ridge_over_W": m["ridge_over_W"], "ridge_over_Vs": m["ridge_over_Vs"]}
    report["brightness"] = bright
    # 3b. grain of wide vessels: bars of 50 um whose brightness swings along their axis with a period of 6 px
    grain = {}
    for c in (0.0, 0.1, 0.2):
        fine = np.zeros((big[0] * SUB, big[1] * SUB))
        along = (np.arange(big[0] * SUB) + 0.5) / SUB
        for col in (60, 110, 190, 240):
            fine[:, (col - 2) * SUB + SUB // 2 : (col + 3) * SUB + SUB // 2] = (180.0 * (1.0 + c * np.sin(2 * np.pi * along / 6.0)))[:, None]
        img = fine.reshape(big[0], SUB, big[1], SUB).mean(axis=(1, 3)) + 5.0
        m = S.measure(img, UM, whole=True)
        run_gain = np.sin(np.pi * S.WIDE_RUN / 6.0) / (S.WIDE_RUN * np.sin(np.pi / 6.0))
        expected = c * (1 - run_gain) / np.sqrt(2.0) * (np.sin(np.pi / 6.0) / (np.pi / 6.0)) * np.exp(-2 * np.pi**2 * S.LIGHT_PX**2 / 36.0) * 180.0 / 185.0
        grain[str(c)] = {"planted_swing": c, "expected": float(expected), "returned": m.get("wide_grain"), "pixels": m.get("wide_grain_px")}
    report["wide_grain"] = grain
    # 4. free ends at equal length: 28 bright segments of 36 px and 14 dim ones; the cut must drop the dim
    segs = []
    for i, r in enumerate(range(8, 88, 6)):
        segs += [(r, 6, r, 42, 160.0), (r, 51, r, 87, 160.0)] if i % 3 != 2 else [(r, 6, r, 87, 60.0)]
    n_bright = sum(1 for s in segs if s[4] == 160.0)
    img = draw(shape, segs, 15.0, floor=3.0)
    area = (91 - 2 * S.BORDER) ** 2 * (UM * 1e-3) ** 2
    planted_mm = n_bright * 36 * UM * 1e-3 / area
    m = S.measure(img, UM, target_mm=0.9 * planted_mm)
    report["ends"] = {"bright_segments": n_bright, "planted_length_mm_per_mm2": planted_mm, "asked_length": 0.9 * planted_mm, "length_at_cut": m.get("length_at_cut"), "planted_ends_per_mm": 2 * n_bright / (0.9 * planted_mm * area), "returned_ends_per_mm": m.get("ends_per_mm"), "cut_over_W": m.get("cut15_over_W")}
    # 5. closed cells: a grid of lines 12 px apart; whole, with every wall broken, with half of the cells' walls broken
    def grid(broken: str) -> np.ndarray:
        lines = list(range(9, 88, 12))
        segs = []
        for a in lines:
            for b0, b1 in zip(lines[:-1], lines[1:]):
                j = lines.index(b0)
                gap = broken == "all" or (broken == "half" and j % 2 == 0)
                for seg in ([(b0, b0 + 4), (b0 + 8, b1)] if gap else [(b0, b1)]):
                    segs.append((a, seg[0], a, seg[1], 150.0))
                    segs.append((seg[0], a, seg[1], a, 150.0))
        return draw(shape, segs, 15.0, floor=3.0)

    cells = {}
    for name in ("none", "half", "all"):
        img = grid(name)
        length = S.measure(img, UM, target_mm=1.0)
        full = float(np.round(0.8 * (length.get("ridge_mm") or 20.0), 2))
        m = S.measure(img, UM, target_mm=full)
        cells[name] = {"asked_length": full, "closed_share": m.get("closed_share"), "ends_per_mm": m.get("ends_per_mm")}
    report["closed"] = cells
    out = HERE.parent / "out" / "planted_mystats.json"
    out.write_text(json.dumps(report, indent=1) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
