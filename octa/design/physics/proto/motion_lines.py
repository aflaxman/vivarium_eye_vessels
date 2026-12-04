"""Rate and look of motion lines: the line detector of measure.py on many rendered scans of one
eye (16 seeds per 3 mm preset), beside what was planted and beside the real pictures.

    python motion_lines.py BUILD_DIR REAL_MEASURES.json

Writes BUILD_DIR/motion_lines.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import interchange as ix
import measure
import measure_render
import octa_instrument as oi

REAL = {"angiovue_3mm": "angiovue_3mm_superficial_rose", "triton_3mm": "triton_3mm_superficial_octagon", "plex_3mm": "plex_3mm_superficial_aroma"}
SEEDS = range(100, 116)


def main() -> None:
    build = Path(sys.argv[1])
    real = json.loads(Path(sys.argv[2]).read_text())
    nodes, segments, meta = ix.load(measure_render.STANDIN / "eye2001_3mm")
    layers = measure_render.standin_layers(meta)
    path = build / "motion_lines.json"
    out = json.loads(path.read_text()) if path.exists() else {}
    for name, real_key in REAL.items():
        if sys.argv[3:] and name not in sys.argv[3:]:
            continue
        preset = oi.PRESETS[name]
        um = 1000.0 * preset.field_mm / preset.export_px
        rows = {"rows": [], "cols": []}
        looks = {"rows": [], "cols": []}
        planted, planted_lines, found_planted = [], 0, 0
        for seed in SEEDS:
            result = oi.render(nodes, segments, layers, preset, seed=seed, slabs=("superficial",))
            picture = result["slabs"]["superficial"]["picture"].astype(float)
            measured = measure.measure_picture(picture, um, profiles=False)
            scale = max(measured["plateau"]["plateau"] - measured["background"].get("mean", 0.0), 1.0)
            events = [e for plan in result["events"] for e in plan if e["kind"] == "motion"]
            planted.append(len(events))
            for axis in ("rows", "cols"):
                lines = measured["lines"][axis]
                rows[axis].append(lines["bright"] + lines["dark"] + lines["breaks"])
                for kind in ("bright", "dark"):
                    looks[axis] += [[w, e / scale] for w, e in zip(lines[f"{kind}_widths"], lines[f"{kind}_excess"])]
            # share of the planted lines of the x-fast volume that the detector finds within a line
            first = [e for e in result["events"][0] if e["kind"] == "motion"]
            at = measured["lines"]["rows"]["bright_at"] + measured["lines"]["rows"]["dark_at"]
            scale_rows = picture.shape[0] / preset.b_scans
            for event in first:
                planted_lines += 1
                found_planted += any(abs(a - event["line"] * scale_rows) <= 2 for a in at)
        r = real["sets"][real_key]
        out[name] = {
            "rendered_scans": len(planted),
            "planted_motion_events_per_scan": float(np.mean(planted)),
            "rendered_row_events_per_picture": float(np.mean(rows["rows"])),
            "rendered_col_events_per_picture": float(np.mean(rows["cols"])),
            "rendered_share_of_pictures_with_row_event": float(np.mean(np.array(rows["rows"]) > 0)),
            "rendered_row_event_width_median_px": float(np.median([w for w, _ in looks["rows"]])) if looks["rows"] else None,
            "rendered_row_event_excess_median": float(np.median([abs(e) for _, e in looks["rows"]])) if looks["rows"] else None,
            "share_of_planted_lines_found": found_planted / planted_lines if planted_lines else None,
            "real_row_events_per_picture": r["summary"]["lines.rows.events"]["mean"],
            "real_col_events_per_picture": r["summary"]["lines.cols.events"]["mean"],
            "real_share_of_pictures_with_row_event": r["share_with_row_event"],
            "real_row_event_looks": {k: v for k, v in r["line_looks"].items() if k.startswith("rows")},
            "real_pictures": r["pictures"],
        }
        print(name, json.dumps(out[name]), flush=True)
    path.write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
