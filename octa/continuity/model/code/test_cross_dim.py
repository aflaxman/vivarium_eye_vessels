"""Test of cross_dim.py: a ladder (rails along the rows 8 px apart, a rung every 12 px), drawn 2 px wide; the
rungs at 0.6 of the rails, and at the brightness of the rails. Known answers: 0.6 and 1.0."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cross_dim as cd  # noqa: E402

checks = []


def check(name, value, expected, tolerance):
    ok = bool(abs(value - expected) <= tolerance)
    checks.append({"check": name, "value": float(value), "expected": expected, "tolerance": tolerance, "ok": ok})
    print(f"{'ok  ' if ok else 'FAIL'} {name}: {value:.3f} (expected {expected} +- {tolerance})")


def ladder(rung: float, size: int = 90):
    label = np.zeros((size, size), bool)
    picture = np.full((size, size), 10.0)
    for r in range(4, size - 2, 8):
        label[r : r + 2, :] = True
        picture[r : r + 2, :] = 150.0
    for c in range(6, size - 2, 12):
        for r in range(4, size - 10, 8):
            label[r + 2 : r + 8, c : c + 2] = True
            picture[r + 2 : r + 8, c : c + 2] = 150.0 * rung
    picture[:2, :2] = 200.0
    return label, picture


for rung, want in ((0.6, 0.6), (1.0, 1.0)):
    m = cd.measure(*ladder(rung))
    check(f"rungs at {rung} of the rails: aligned blocks of the nine", m["aligned_blocks"], 9, 5)
    check(f"rungs at {rung} of the rails: across over along", m["across_over_along"], want, 0.08)
(Path(__file__).resolve().parent.parent / "out" / "test_cross_dim.json").write_text(json.dumps(checks, indent=1))
bad = [c for c in checks if not c["ok"]]
print(f"{len(checks) - len(bad)} of {len(checks)} checks pass")
sys.exit(1 if bad else 0)
