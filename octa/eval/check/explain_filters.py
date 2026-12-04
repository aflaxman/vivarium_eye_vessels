"""Audit, task 5: why are the harness's vesselness rows above the published Frangi values on
Giarratano (0.868 against 0.769) and ROSE-1 superficial (0.723 against 0.670)?

H: the published filter was run with fixed scales and only its threshold (and smallest object)
was tuned; the harness also searches the scales, beta and c on the training images.
E: the harness's own filter with the scales fixed at 1, 2, 3 px, beta 0.5 and c at half the largest
Hessian norm (the usual defaults), threshold and smallest object from the training images.

    python -I explain_filters.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "code"))
import datasets  # noqa: E402
import filters  # noqa: E402
import metrics  # noqa: E402

lines = []
for test in ("giarratano", "rose1_svc", "octa500_3m"):
    info = datasets.INFO[test]
    train, tst = datasets.load(test, "train"), datasets.load(test, "test")
    if len(train) > 30:
        train = [train[i] for i in np.linspace(0, len(train) - 1, 30).round().astype(int)]
    rec = json.loads((HERE.parent / "runs" / f"filter__{test}__vesselness.json").read_text())
    for label, grid in (("scales 1, 2, 3 px, beta 0.5, c 0.5 (defaults)", {"sigmas": ((1.0, 2.0, 3.0),), "beta": (0.5,), "c_rel": (0.5,)}),
                        ("scales 1, 2, 3 px, beta and c searched", {"sigmas": ((1.0, 2.0, 3.0),), "beta": (0.5, 1.0, 2.0), "c_rel": (0.125, 0.25, 0.5)})):
        best = filters._search(train, info, grid, filters.VESSELNESS_T, filters.vesselness_map)
        d = [metrics.score(filters.remove_small(filters.vesselness_map(filters._prep(s), **best["params"]) > best["cut"], best["min_size"]),
                           s.target, s.centre, s.valid)["dice"] for s in tst]
        t = (f"{test:11s} {label:45s}: test Dice {np.mean(d):.3f} (cut {best['cut']}, min size {best['min_size']}, training score {best['score']:.3f}); "
             f"harness row with its full search: {rec['summary']['dice']['mean']:.3f} {rec['params']}")
        print(t, flush=True)
        lines.append(t)
(HERE / "out" / "explain_filters.log").write_text("\n".join(lines) + "\n")
