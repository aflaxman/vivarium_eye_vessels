"""Repeat kept measurements on chosen networks and compare with the kept result files, number by
number. verify_kept.py m24 mesh fovea3_2001   (measurement, design, network)

Prints how many numbers agree to 4 significant digits and lists those that do not."""

from __future__ import annotations

import json
import sys
import time

import numpy as np

import netlib as nl
from paths import WORK


def flat(o, prefix=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from flat(v, f"{prefix}{k} / ")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from flat(v, f"{prefix}[{i}] / ")
    else:
        yield prefix[:-3], o


def compare(new: dict, old: dict) -> None:
    a, b = dict(flat(nl.rounded(new))), dict(flat(old))
    same = different = missing = 0
    for key, value in a.items():
        if key not in b:
            missing += 1
            continue
        other = b[key]
        if isinstance(value, float) and isinstance(other, (int, float)) and not isinstance(other, bool):
            ok = abs(value - other) <= 2e-4 * max(abs(value), abs(other), 1e-12)
        else:
            ok = value == other
        same += ok
        different += not ok
        if not ok:
            print("   differs:", key, "| now", value, "| kept", other)
    only_old = [k for k in b if k not in a]
    print(f"   {same} numbers agree, {different} differ, {missing} are new in this code, {len(only_old)} only in the kept file")
    for k in only_old[:10]:
        print("   only kept:", k)


def main() -> None:
    what, design, name = sys.argv[1:4]
    start = time.time()
    net = nl.load(design, name)
    if what == "m24":
        import m24_fovea

        new = m24_fovea.measure(net)
        old = json.loads((WORK / "m24.json").read_text())[design][name]
    elif what == "m57":
        import m57_wiring_flow

        new = m57_wiring_flow.measure(net)
        old = json.loads((WORK / "m57.json").read_text())[design][name]
    elif what == "m6":
        import m6_free_zone

        new = m6_free_zone.measure(net, ((0.0, 0.0), 0.7))
        old = json.loads((WORK / "m6.json").read_text())[design][name]
    elif what == "m9":
        import m9_overlap

        new = m9_overlap.compare(net, nl.load(design, "fovea6_2001"))
        old = json.loads((WORK / "m9.json").read_text())[design]
    else:
        raise SystemExit("unknown measurement")
    print(what, design, name, f"{time.time() - start:.1f} s")
    compare(new, old)


if __name__ == "__main__":
    main()
