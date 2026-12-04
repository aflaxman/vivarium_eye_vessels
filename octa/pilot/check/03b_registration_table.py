"""The registration measurements of 03_registration.py as one table, and which pictures fail.

    /opt/vev/bin/python -I -B 03b_registration_table.py

Per set and label: pictures whose whole-pixel best is not (0, 0), with what their acquisition drew
(from the colleague's records); the fraction of a pixel by which the picture's content lies below (rows)
and right (columns) of the label, for odd and even (mirrored) seeds; the share of 16-line bands in
which the label lies a pixel or more beside the best place. Writes out/registration_table.md.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402

import checklib as cl  # noqa: E402


def what_drawn(name: str, sample: str) -> str:
    r = cl.record(name, sample)
    if r["instrument"] == "physics":
        s = r["strengths"]
        events = [e for volume in r["events"] for e in volume]
        largest = max((max(abs(v) for v in e.get("offset_um", [0, 0])) for e in events), default=0)
        return f"doubling {s['doubling_um']:.0f} um, {len(events)} events up to {largest:.0f} um, motion x{s['motion']:.1f}"
    e0, e1 = r["events"]
    return f"first volume up to {e0['largest_shift_quarter_px'] / 4:.2f} px in {e0['breaks']} breaks, second up to {e1['largest_shift_quarter_px'] / 4:.2f} px in {e1['breaks']} breaks"


def main() -> None:
    lines = ["| set | label | pictures with a label | whole-pixel best not (0,0) | rows: odd / even seeds (px) | columns: odd / even seeds (px) | "
             "spread of the fraction (half 5-95 % range, rows / columns) | bands off | pictures with a band off |", "|---|---|---|---|---|---|---|---|---|"]
    failures = []
    for name in cl.set_names():
        result = json.loads((cl.OUT / "registration" / f"{name}.json").read_text())
        for kind in cl.labels_of(name):
            rows = [r for r in result["rows"] if r["label"] == kind and not r.get("empty")]
            if not rows:
                lines.append(f"| {name} | {kind} | 0 | - | - | - | - | - | - |")
                continue

            def med(key, parity):
                v = [r[key] for r in rows if r["seed"] % 2 == parity and r[key] == r[key]]
                return float(np.median(v))

            def spread(key):
                v = [r[key] for r in rows if r[key] == r[key]]
                return (np.percentile(v, 95) - np.percentile(v, 5)) / 2

            off = [r for r in rows if (r["whole_best_rows"], r["whole_best_columns"]) != (0, 0)]
            for r in off:
                failures.append(f"{name} {kind} {r['sample']}: best move (rows, columns) ({r['whole_best_rows']}, {r['whole_best_columns']}); {what_drawn(name, r['sample'])}")
            bands = sum(r["bands_of_rows"] + r["bands_of_columns"] for r in rows)
            bands_off = sum(r["bands_of_rows_off"] + r["bands_of_columns_off"] for r in rows)
            pictures = sum(1 for r in rows if r["bands_of_rows_off"] + r["bands_of_columns_off"] > 0)
            lines.append(f"| {name} | {kind} | {len(rows)} | {len(off)} | {med('fine_rows', 1):+.2f} / {med('fine_rows', 0):+.2f} | {med('fine_columns', 1):+.2f} / {med('fine_columns', 0):+.2f} | "
                         f"{spread('fine_rows'):.2f} / {spread('fine_columns'):.2f} | {bands_off} of {bands} ({100 * bands_off / bands:.1f} %) | {pictures} |")
    text = "\n".join(lines) + "\n\nPictures whose whole-pixel best is not (0, 0):\n\n" + "\n".join(f"- {f}" for f in failures) + "\n"
    (cl.OUT / "registration_table.md").write_text(text)
    print(text)
    # which pictures fail in any label, by instrument
    by = {}
    for f in failures:
        name, kind, sample = f.split(":")[0].split()
        by.setdefault(cl.parts(name)[1], set()).add(sample)
    for instrument, samples in by.items():
        print(instrument, "pictures that fail in at least one label and set:", sorted(samples))


if __name__ == "__main__":
    main()
