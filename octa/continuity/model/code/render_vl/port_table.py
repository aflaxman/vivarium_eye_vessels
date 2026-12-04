"""The check of the port as a table: the common renderer as it is and with the patch, beside the chain of this
part on the same networks (A0, VL, VLB) and the real pictures, by the same measures.

    python port_table.py     -> out/port_table.md (and printed)"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HERE / "code"))
import tables_m as tm  # noqa: E402

ROWS = [
    ("cut that leaves 15 mm/mm2 (W)", ("at_length", 15.0, "cut"), 3),
    ("rater's closed share", "cc_rater_rule", 3),
    ("closed share at 15 mm/mm2", ("at_length", 15.0, "cc_closed"), 3),
    ("links at 14 mm/mm2", ("at_length_main", 14.0, "share_in_links"), 3),
    ("beading", "bead_cv", 3),
    ("tracer: free ends per mm", "tr_ends_per_mm", 1),
    ("floor level (W)", "floor_level", 3),
    ("grain of the floor (W)", "floor_grain", 3),
    ("judge: ridges over V", "judge_ridge_brightness_rel", 3),
    ("judge: grain of wide vessels", "judge_wide_grain_cv", 3),
]
JUDGE_REAL = {"angiovue_3mm": {"judge_ridge_brightness_rel": 0.556, "judge_wide_grain_cv": 0.098}, "triton_3mm": {"judge_ridge_brightness_rel": 0.513, "judge_wide_grain_cv": 0.062}}


def med(rows: list, key) -> float:
    values = [tm.value(r, key) for r in rows]
    values = [v for v in values if v is not None and np.isfinite(v)]
    return float(np.median(values)) if values else float("nan")


def main() -> None:
    text = []
    for device in ("angiovue_3mm", "triton_3mm", "plex_3mm"):
        path = HERE / "out" / f"port__{device}.jsonl"
        if not path.exists():
            continue
        port = [json.loads(line) for line in path.read_text().splitlines()]
        nets = sorted({r["net"] for r in port})
        chain = [json.loads(line) for line in (HERE / "out" / f"models__{device}.jsonl").read_text().splitlines()] if (HERE / "out" / f"models__{device}.jsonl").exists() else []
        for slab in ("superficial", "deep"):
            cols = tm.columns(device, slab, variants=[])
            real_name = next((k for k in cols if k.startswith("real")), None)
            groups = [(f"renderer as it is", [r for r in port if r["variant"] == "renderer_asis" and r["slab"] == slab]),
                      ("chain A0", [r for r in chain if r["variant"] == "A0" and r["slab"] == slab and r["net"] in nets]),
                      ("renderer with the patch", [r for r in port if r["variant"] == "renderer_vl" and r["slab"] == slab]),
                      ("chain VL", [r for r in chain if r["variant"] == "VL" and r["slab"] == slab and r["net"] in nets]),
                      ("chain VLB", [r for r in chain if r["variant"] == "VLB" and r["slab"] == slab and r["net"] in nets])]
            groups = [(name, rows) for name, rows in groups if rows]
            text += [f"### {device}, {slab} ({', '.join(nets)}; medians)", "", "| quantity | real | " + " | ".join(f"{name} (n {len(rows)})" for name, rows in groups) + " |", "|---|---|" + "---|" * len(groups)]
            for label, key, digits in ROWS:
                if isinstance(key, str) and key.startswith("judge"):
                    real = JUDGE_REAL.get(device, {}).get(key) if slab == "superficial" else None
                    real_cell = f"{real:.{digits}f}" if real is not None else "-"
                else:
                    real_cell = f"{med(cols[real_name], key):.{digits}f}" if real_name else "-"
                cells = []
                for _, rows in groups:
                    v = med(rows, key)
                    cells.append(f"{v:.{digits}f}" if np.isfinite(v) else "-")
                text.append(f"| {label} | {real_cell} | " + " | ".join(cells) + " |")
            text.append("")
        for variant in ("renderer_asis", "renderer_vl"):
            rows = [r for r in port if r["variant"] == variant and r["slab"] == "superficial"]
            if rows:
                text.append(f"{device} {variant}: scene {np.median([r['scene_seconds'] for r in rows]):.0f} s, one acquisition {np.median([r['render_seconds'] for r in rows]):.0f} s, labels {np.median([r['label_seconds'] for r in rows]):.0f} s; "
                            f"plateau gain {rows[0]['plateau_gain']:.3f}; white {rows[0].get('white_v')}; visible share of the centre lines, superficial / deep: "
                            f"{np.median([r['visible_share']['superficial'] for r in rows]):.3f} / {np.median([r['visible_share']['deep'] for r in rows]):.3f} "
                            f"(capillaries {np.median([r['visible_share_capillary']['superficial'] for r in rows]):.3f} / {np.median([r['visible_share_capillary']['deep'] for r in rows]):.3f})")
        text.append("")
    (HERE / "out" / "port_table.md").write_text("\n".join(text) + "\n")
    print("\n".join(text))


if __name__ == "__main__":
    main()
