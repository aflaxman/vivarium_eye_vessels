"""Audit: does the corrected reader (code/simset.py) hand on exactly what the reader as found did,
for the sets that the tables were made from? Every sample of both sets of the earlier simulator,
for every label policy and both parts: images, targets and centre lines compared array for array.

    python -I regress_simset.py
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "code"))
import datasets  # noqa: E402
import simset as new  # noqa: E402

spec = importlib.util.spec_from_file_location("simset_as_found", HERE / "out" / "code_before_fix" / "simset.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)

n = bad = 0
for folder, tests in ((HERE.parent / "simsets" / "kreitner2024", ("giarratano", "octa500_3m", "rose1_svc", "rose1_dvc", "rose1_svc_thick")),
                      (HERE.parent / "simsets" / "kreitner2024_strokes", ("octa500_3m",))):
    for test in tests:
        info = datasets.INFO[test]
        for part in ("train", "val"):
            a, wa = old.load(folder, info, part)
            b, wb = new.load(folder, info, part)
            same = len(a) == len(b) and wa == wb
            for x, y in zip(a, b):
                n += 1
                ok = (x.sid == y.sid and np.array_equal(x.image, y.image) and np.array_equal(x.target, y.target) and x.target.dtype == y.target.dtype
                      and ((x.centre is None and y.centre is None) or np.array_equal(x.centre, y.centre)))
                bad += int(not ok)
            print(f"{folder.name:22s} {test:16s} {part:5s}: {len(a)} samples, warnings equal {wa == wb}, lists equal in length {same}", flush=True)
print(f"{n} samples compared, {bad} differ")
(HERE / "out" / "regress_simset.log").write_text(f"{n} samples of the two sets of the earlier simulator read with simset.py as found and as corrected, for every label policy: {bad} differ\n")
sys.exit(1 if bad else 0)
