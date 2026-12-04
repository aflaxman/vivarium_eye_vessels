"""Test of closed_parts.py. A square net of thin lines (cells of 6 x 6 px inside walls of one pixel, 10 um
pixels: 3600 um2) on 141 x 141 px; a wide bar of 5 px in place of one wall, from frame to frame.
Known answers: with no bar every cell away from the frame is closed; with the bar the cells of the two rows
that touch it are closed only with its help: `bed` loses them, `all` keeps them."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import closed_parts as cp  # noqa: E402

CHECKS = []


def check(name, value, expected, tolerance):
    ok = bool(abs(value - expected) <= tolerance)
    CHECKS.append({"check": name, "value": float(value), "expected": float(expected), "tolerance": tolerance, "ok": ok})
    print(f"{'ok  ' if ok else 'FAIL'} {name}: {value:.4f} (expected {expected:.4f} +- {tolerance})")


size = 141
img = np.zeros((size, size))
img[::7, :] = 150.0
img[:, ::7] = 150.0
none = np.zeros((size, size), dtype=bool)
m = cp.closed_parts(img, 10.0, 60.0, none)
cells = 20 * 20  # cells of 6 x 6 px, all inside (the frame is wall)
check("net without a wide vessel: all the ground is closed", m["all"], 1.0, 1e-9)
check("net without a wide vessel: the bed's cells are all of it", m["bed"], 1.0, 1e-9)
wide = np.zeros((size, size), dtype=bool)
wide[68:73, :] = True  # 5 px about the wall of row 70
img2 = img.copy()
img2[wide] = 250.0
m = cp.closed_parts(img2, 10.0, 60.0, wide)
# the bar covers rows 68 to 72; grown by one pixel: rows 67 to 73; the cells of the rows 64-69 and 71-76 lose 3 of their 6 rows each
ground_all = cells * 36 - 2 * 20 * 6 * 2  # the bar hides 2 rows of each of the two rows of cells
check("net with a wide bar: every cell is still closed with its help", m["all"], 1.0, 1e-9)
bed_ground = cells * 36 - 2 * 20 * 6 * 3
bed_closed = (cells - 2 * 20) * 36
check("net with a wide bar: the cells that touch it are not closed by the bed alone", m["bed"], bed_closed / bed_ground, 1e-9)
check("net with a wide bar: closed with the help of the bar", m["with_wide"], 1.0 - bed_closed / ground_all, 1e-9)
# a gap of one pixel in every wall of the bed: nothing is closed without the bar, and with it only the two rows beside it... which leak through their other walls too
img3 = img2.copy()
img3[3::7, ::7] = 0.0
img3[::7, 3::7] = 0.0
img3[wide] = 250.0
m = cp.closed_parts(img3, 10.0, 60.0, wide)
check("leaking net with a wide bar: nothing closed", m["all"], 0.0, 1e-9)
(Path(__file__).resolve().parent.parent / "out" / "test_closed_parts.json").write_text(json.dumps(CHECKS, indent=1))
bad = [c for c in CHECKS if not c["ok"]]
print(f"{len(CHECKS) - len(bad)} of {len(CHECKS)} checks pass")
sys.exit(1 if bad else 0)
