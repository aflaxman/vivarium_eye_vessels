"""The tables of update.md: a choice of the rows of out/table_update.json (tables_update.py), per device and slab.

    python -I -B condensed_tables.py     -> out/condensed_tables.md (and printed)

Per device and slab two tables: round 1 "units" (median of the eyes 6001 to 6004) under the forms of both
versions, and eye 6001 of each design of round 2 as "all / vl / vlb / vl with the switches". Real: median (SD
between pictures) of the development set. Nothing is summed; a row is one quantity by one measurement.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
STORE = json.loads((HERE / "out" / "table_update.json").read_text())
REAL_SETS = {"angiovue_3mm": "ROSE-1 training folders (30; numbers only)", "triton_3mm": "OCTAGON (36)", "plex_3mm": "AROMA graded Good (109)"}
UNITS = ("before: all", "before: loss", "vl", "vlb", "vl, switches", "vlb, switches")
DESIGN = ("before: all", "vl", "vlb", "vl, switches")
PROBES = ("probe: vl, 3/4 of the deep strands", "probe: vlb, 3/4 of the deep strands")
ROWS = {
    "superficial": [
        ("cut that leaves 15 mm/mm2 of line (W)", 3, "target 1"),
        ("rater's closed share (enlarged twice, 0.4 W)", 3, "target 2"),
        ("the same, computed at the cut itself", 3, "target 4: closed share at the cut that leaves 15 mm/mm2"),
        ("free ends per mm at the cut that leaves 15 mm/mm2", 1, "target 3"),
        ("tracer: free ends per mm", 1, "target 9"),
        ("beading (SD over mean along the lines)", 3, "target 6"),
        ("floor level in the ring (W)", 3, "target 8"),
        ("grain of the floor in the ring (W)", 3, "target 8"),
        ("black pixels in the ring", 3, "target 8"),
        ("99th percentile W (grey)", 0, ""),
        ("plateau of wide vessels V (grey)", 0, "judge"),
        ("capillary ridges over V", 3, "judge"),
        ("grain of wide vessels, CV", 3, "judge"),
        ("beading of ridges, CV", 3, "judge"),
        ("grey beside a ridge over V", 3, "judge"),
        ("width of capillary ridges (um)", 1, "judge"),
        ("pit: mean over V", 3, "judge"),
        ("pit: SD over V", 3, "judge"),
        ("ring at the pit's edge: mean over V", 3, "judge"),
        ("median grey over V (not fitted)", 3, "judge; a network decides it"),
        ("skeleton, mm/mm2 (not fitted)", 1, "judge; a network decides it"),
    ],
    "deep": [
        ("cut that leaves 15 mm/mm2 of line (W)", 3, "target 1"),
        ("rater's closed share (enlarged twice, 0.4 W)", 3, "target 2"),
        ("the same, computed at the cut itself", 3, "closed share at the cut that leaves 15 mm/mm2"),
        ("free ends per mm at the cut that leaves 15 mm/mm2", 1, "target 3"),
        ("tracer: free ends per mm", 1, "target 9"),
        ("beading (SD over mean along the lines)", 3, "target 6"),
        ("floor level in the ring (W of the deep slab)", 3, "target 8"),
        ("grain of the floor in the ring (W)", 3, "target 8"),
        ("99th percentile W (grey)", 0, ""),
        ("capillary ridges over V", 3, "judge"),
        ("grey beside a ridge over V", 3, "judge"),
        ("width of capillary ridges (um)", 1, "judge"),
        ("copy of wide superficial vessels", 3, "judge"),
        ("grey on wide superficial vessels", 1, "judge"),
        ("correlation with the superficial slab", 3, "judge"),
        ("median grey over V (not fitted)", 3, "judge; a network decides it"),
        ("skeleton, mm/mm2 (not fitted)", 1, "judge; a network decides it"),
    ],
}


def fmt(value, digits: int) -> str:
    return "-" if value is None or value != value else f"{value:.{digits}f}"


def main() -> None:
    text = []
    for device, slabs in STORE.items():
        for slab in ("superficial", "deep"):
            groups = slabs.get(slab, {})
            units = groups.get("units, 4 eyes", {})
            columns = UNITS + (PROBES if slab == "deep" else ())
            text += [f"**{device}, {slab} slab.** Real: {REAL_SETS[device]}. Round 1 \"units\", median of the eyes 6001 to 6004 (the probes: eye 6001).", "",
                     "| quantity | real (SD) | all | loss | vl | vlb | PROBE: vl, switches | PROBE: vlb, switches |" + (" PROBE: vl, 3/4 deep | PROBE: vlb, 3/4 deep |" if slab == "deep" else ""),
                     "|---|---|---|---|---|---|---|---|" + ("---|---|" if slab == "deep" else "")]  # fmt: skip
            for name, digits, note in ROWS[slab]:
                row = units.get(name)
                if not row:
                    continue
                real = "-" if row.get("real") is None else f"{fmt(row['real'], digits)} ({fmt(row.get('real_sd'), digits)})"
                cells = [fmt(row.get(title), digits) for title in columns]
                label = name if name != "the same, computed at the cut itself" else "closed share at the cut that leaves 15 mm/mm2, computed at the cut"
                text.append(f"| {label} | {real} | " + " | ".join(cells) + " |")
            text += ["", f"Eye 6001 of each design of round 2, {device}, {slab}: all / vl / vlb / PROBE (vl with the switches).", "", "| quantity | real (SD) | lobules | sprouts | fitted |", "|---|---|---|---|---|"]
            for name, digits, note in ROWS[slab]:
                rows = [groups.get(f"{design} 6001", {}).get(name) for design in ("lobules", "sprouts", "fitted")]
                if not any(rows):
                    continue
                first = next(r for r in rows if r)
                real = "-" if first.get("real") is None else f"{fmt(first['real'], digits)} ({fmt(first.get('real_sd'), digits)})"
                cells = ["-" if not r else " / ".join(fmt(r.get(title), digits) for title in DESIGN) for r in rows]
                label = name if name != "the same, computed at the cut itself" else "closed share at the cut that leaves 15 mm/mm2, computed at the cut"
                text.append(f"| {label} | {real} | " + " | ".join(cells) + " |")
            text.append("")
    (HERE / "out" / "condensed_tables.md").write_text("\n".join(text) + "\n")
    print("\n".join(text))


if __name__ == "__main__":
    main()
