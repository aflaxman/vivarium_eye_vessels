"""Tests of the table (mh_table.py) on results whose cells are known.

    ./py.sh tests/test_table.py            -> tests/results/test_table.json

Two made-up results with two acquisitions each and a made-up probe (pictures only), on Triton in form VL:
a cell is the mean of the acquisitions, the last column is the pooled SD of one acquisition, a column
that has nothing in a section is left out of it, and no row adds rows up. The network block is that of the
synthetic network of the tests (tests/synthetic.py), whose numbers are known by hand.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import mh_net as N  # noqa: E402
import mh_network as MW  # noqa: E402
import mh_pictures as MP  # noqa: E402
import mh_table as MT  # noqa: E402
import synthetic  # noqa: E402

CHECKS: list = []


def check(name: str, got, want) -> None:
    ok = got == want
    CHECKS.append({"check": name, "got": got, "want": want, "pass": bool(ok)})
    print(("pass  " if ok else "FAIL  ") + f"{name}: got {got!r}, want {want!r}", flush=True)


def shot(seed: int, level: float, circles: list, classes: list | None) -> dict:
    """One acquisition whose every continuity row is `level` and whose counts per circle are `circles`."""
    per = dict(zip(MP.CIRCLES, [float(v) for v in circles]))
    return {"seed": seed, "rows": {name: level for name, _, _ in MP.PICTURE_ROWS},
            "spokes": {"stand_out": per, "spokes": per, "crossings": per, "width_classes_1.2mm": dict(zip(MP.WIDTH_NAMES, classes)) if classes else None},
            "mycount": {"T 0.50": per, "T 0.60": per, "spokes": per}}  # fmt: skip


def result(name: str, shots: list, network: dict | None) -> dict:
    out = {"name": name, "pictures": {"devices": {"triton_3mm": {"VL": shots}}}}
    if network is not None:
        out["network"] = network
    return out


def cells_of(text: str, section: str, row: str) -> list:
    """The cells of one row of one section of a table (the quantity and the real value left out)."""
    inside = False
    for line in text.splitlines():
        if line.startswith("### "):
            inside = line[4:].startswith(section)
        elif inside and line.startswith(f"| {row} |"):
            return [c.strip() for c in line.strip().strip("|").split("|")][2:]
    raise KeyError((section, row))


def heads_of(text: str, section: str) -> list:
    lines = text.splitlines()
    for k, line in enumerate(lines):
        if line.startswith("### ") and line[4:].startswith(section):
            return [c.strip() for c in lines[k + 2].strip().strip("|").split("|")][2:]
    raise KeyError(section)


if __name__ == "__main__":
    work = HERE / "work" / "table"
    work.mkdir(parents=True, exist_ok=True)
    network = MW.measure(N.load(synthetic.write(work / "synthetic")))
    a = result("A", [shot(1, 0.10, [4, 8, 12, 16], [1, 2, 3, 4, 5]), shot(2, 0.14, [6, 8, 14, 20], [3, 2, 3, 4, 7])], network)
    b = result("B", [shot(1, 0.30, [5, 5, 5, 5], [0, 0, 0, 0, 0]), shot(2, 0.30, [5, 5, 5, 9], [0, 0, 0, 0, 0])], network)
    probe = result("P", [shot(1, 0.50, [1, 1, 1, 1], None)], None)
    pictures = "Pictures: superficial slab, Triton 3 mm, form VL"
    row = MP.PICTURE_ROWS[1][0]
    stand = "vessels that stand out from the local bed on circles of 0.6 / 0.8 / 1.0 / 1.2 mm (spokes.py)"

    plain = MT.table([a, b, probe], ["A", "B", "P"])
    check("columns of the picture section", heads_of(plain, pictures), ["A", "B", "P"])
    check("a cell is the mean of the acquisitions, both in brackets", cells_of(plain, pictures, row), ["0.120 (0.100, 0.140)", "0.300 (0.300, 0.300)", "0.500"])
    check("a count per circle is the mean per circle", cells_of(plain, pictures, stand), ["5.0 / 8.0 / 13.0 / 18.0", "5.0 / 5.0 / 5.0 / 7.0", "1.0 / 1.0 / 1.0 / 1.0"])
    check("the width classes of a picture that has none are left out of the mean", cells_of(plain, pictures, "of them 26 um and wider"), ["13.0 (12.0, 14.0)", "0.0 (0.0, 0.0)", "-"])
    slab = "Network: what the superficial slab holds"
    check("a result without a network part has no column in the network sections", heads_of(plain, slab), ["A", "B"])
    ring = synthetic.RING_AREA
    known = synthetic.KNOWN["ring_length"]
    want = " / ".join(f"{known[k] / ring:.2f}" for k in ("under 12", "12 to 15", "15 to 20", "20 to 25", "25 and more"))
    check("the drawn length by lumen of the synthetic network, as the table prints it", cells_of(plain, slab, "drawn vessels by lumen: under 12 / 12 to 15 / 15 to 20 / 20 to 25 / 25 um and more"), [want, want])

    spread = MT.table([a, b, probe], ["A", "B", "P"], brackets=False, spread=True)
    check("with the spread: columns", heads_of(spread, pictures), ["A", "B", "P", "SD of one acquisition"])
    # variances 0.0008 and 0 -> pooled SD sqrt(0.0004) = 0.020; the probe has one acquisition and does not enter
    check("with the spread: means alone and the pooled SD of one acquisition", cells_of(spread, pictures, row), ["0.120", "0.300", "0.500", "0.020"])
    pooled = np.sqrt((np.array([2.0, 0.0, 2.0, 8.0]) + np.array([0.0, 0.0, 0.0, 8.0])) / 2.0)
    check("with the spread: pooled SD per circle", cells_of(spread, pictures, stand)[-1], " / ".join(f"{v:.1f}" for v in pooled))
    check("with the spread: no such column where nothing has two acquisitions", heads_of(MT.table([probe], ["P"], spread=True), pictures), ["P"])
    check("with the spread: the network sections have no such column", heads_of(spread, slab), ["A", "B"])

    one_device = MT.table([a], ["A"], devices=("angiovue_3mm",))
    check("picture rows of a device that no result has: none", [line for line in one_device.splitlines() if line.startswith("### Pictures")], [])
    names = [line.split("|")[1].strip().lower() for line in plain.splitlines() if line.startswith("| ") and not line.startswith("| quantity")]
    check("no row adds rows up (no score, total, sum or overall among the quantities)", [n for n in names if any(word in n.split() for word in ("score", "total", "sum", "overall", "composite"))], [])
    sections = [line for line in plain.splitlines() if line.startswith("### ")]
    check("sections of a table without flow and rules", [s[4:].split(":")[0].split(" ")[0] for s in sections], ["Pictures"] + ["Network"] * 5)
    shutil.rmtree(work)
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "test_table.json").write_text(json.dumps(CHECKS, indent=1, default=str) + "\n")
    failed = [c for c in CHECKS if not c["pass"]]
    print(f"\n{len(CHECKS) - len(failed)} of {len(CHECKS)} checks pass")
    sys.exit(1 if failed else 0)
