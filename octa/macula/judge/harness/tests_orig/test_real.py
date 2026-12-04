"""Test of the real reference (mh_real.py): built again from the records, it gives the numbers that the
experiments published.

    ./py.sh tests/test_real.py            -> tests/results/test_real.json

The numbers held against: the table of the continuity model answer (sections 3 (24), (25) and 4: real ROSE-1
and OCTAGON), the closing section of the thin-twigs log (vessels that stand out, spokes, width classes) and
the verification of the thin-twigs experiment (its own counter at T 0.50 and 0.60, mean of the four circles).
Also: the stored real_reference.json is what the records give now, and the two constants of the instrument
forms are the experiment's (read from the text of run_models.py).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import mh_paths as P  # noqa: E402
import mh_pictures as MP  # noqa: E402
import mh_real as MR  # noqa: E402

CHECKS: list = []


def check(name: str, got, want, tol: float = 0.0) -> None:
    ok = abs(float(got) - float(want)) <= tol if isinstance(want, (int, float)) and not isinstance(want, bool) else got == want
    CHECKS.append({"check": name, "got": got, "want": want, "pass": bool(ok)})
    print(("pass  " if ok else "FAIL  ") + f"{name}: got {got}, want {want}" + (f" (+- {tol})" if tol else ""), flush=True)


PUBLISHED = {
    "angiovue_3mm": [0.008, 0.089, 0.326, 0.312, 0.110, 7.6, 0.187, 0.197, 0.141, 0.042, 10.09],
    "triton_3mm": [0.018, 0.158, 0.341, 0.311, 0.096, 6.5, 0.094, 0.181, 0.178, 0.055, 10.39],
}
STAND_OUT = {"triton_3mm": [4.5, 8.9, 11.9, 15.5], "angiovue_3mm": [5.3, 10.1, 12.4, 13.7]}
SPOKES = {"triton_3mm": [0.8, 2.2, 3.2, 3.6], "angiovue_3mm": [0.8, 1.7, 2.7, 4.0]}

if __name__ == "__main__":
    ref = MR.build()
    stored = MR.reference()
    check("the stored reference is what the records give now", {k: ref[k] for k in ("pictures", "spokes", "mycount")} == {k: stored[k] for k in ("pictures", "spokes", "mycount")}, True)
    for device, values in PUBLISHED.items():
        for (name, _, digits), want in zip(MP.PICTURE_ROWS, values):
            check(f"{device}: {name} (median of the real set)", round(ref["pictures"][device]["rows"][name]["median"], 2 if "tracer" in name else digits), want, 0.5 * 10 ** -(2 if "tracer" in name else digits) + 1e-9)
        for c, want in zip(MP.CIRCLES, STAND_OUT[device]):
            check(f"{device}: vessels that stand out on {c} mm (mean of the real set)", round(ref["spokes"][device]["stand_out"][c]["mean"], 1), want, 0.051)
        for c, want in zip(MP.CIRCLES, SPOKES[device]):
            check(f"{device}: spokes among all crossings on {c} mm", round(ref["spokes"][device]["spokes"][c]["mean"], 1), want, 0.051)
    for name, want in zip(MP.WIDTH_NAMES, [1.5, 4.4, 4.6, 3.3, 1.7]):
        check(f"triton_3mm: on 1.2 mm, vessels that stand out and look {name} um wide", round(ref["spokes"]["triton_3mm"]["width_classes_1.2mm"][name]["mean"], 1), want, 0.051)
    my = ref["mycount"]["triton_3mm"]
    check("triton_3mm: the verification's counter at T 0.50, mean of the four circles", round(float(np.mean([my["T 0.50"][c]["mean"] for c in MP.CIRCLES])), 1), 12.5, 0.051)
    check("triton_3mm: the same at T 0.60", round(float(np.mean([my["T 0.60"][c]["mean"] for c in MP.CIRCLES])), 1), 8.2, 0.051)
    check("pictures per real set", [ref["pictures"]["angiovue_3mm"]["scans"], ref["pictures"]["triton_3mm"]["scans"], ref["spokes"]["angiovue_3mm"]["pictures"], ref["spokes"]["triton_3mm"]["pictures"]], [30, 36, 30, 36])
    text = (P.MODEL_CODE / "run_models.py").read_text()
    check("the CV of a look is the experiment's (run_models.CV4)", 'CV4 = {"angiovue_3mm": 0.60, "triton_3mm": 0.35' in text and MP.CV4 == {"angiovue_3mm": 0.60, "triton_3mm": 0.35}, True)
    check("form VL is the experiment's variant VL", '"VL": dict(family="estimator", cv4=True, looks="height")' in text and MP.FORMS["VL"] == dict(family="estimator", looks="height", trains=False), True)
    check("form VLB is the experiment's variant VLB", '"VLB": dict(family="estimator", cv4=True, looks="height", trains=True)' in text and MP.FORMS["VLB"] == dict(family="estimator", looks="height", trains=True), True)
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "test_real.json").write_text(json.dumps(CHECKS, indent=1, default=str) + "\n")
    failed = [c for c in CHECKS if not c["pass"]]
    print(f"\n{len(CHECKS) - len(failed)} of {len(CHECKS)} checks pass")
    sys.exit(1 if failed else 0)
