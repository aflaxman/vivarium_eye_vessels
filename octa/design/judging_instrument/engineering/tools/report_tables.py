"""Tables of the run matrix for the report, one file per prototype.

    python -I -B report_tables.py RUNS.jsonl OUT_DIR

Writes OUT_DIR/matrix_physics.md, matrix_export.md, asis_physics.md, asis_export.md and numbers.json. CPU seconds; ranges
over the capillary designs. A run made again replaces the earlier record of the same key.
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

FIELD = {"fovea3": "fovea, 3 mm", "temporal3": "3 mm field 6 mm temporal superior", "fovea6": "fovea, 6 mm", "disc4p5": "disc"}
ORDER = {"fovea3": 0, "temporal3": 1, "fovea6": 2, "disc4p5": 3}


def field_of(network: str) -> str:
    return network.split("_", 1)[1].rstrip("b")


def span(values: list[float], digits: int = 1, scale: float = 1.0) -> str:
    v = [x * scale for x in values if x is not None]
    if not v:
        return "-"
    lo, hi = min(v), max(v)
    return f"{lo:.{digits}f} to {hi:.{digits}f}" if round(hi, digits) > round(lo, digits) else f"{lo:.{digits}f}"


def clean_peak(r: dict) -> float | None:
    """Peak of acquisition and labels, without a response table computed in the same process."""
    if r["prototype"] == "export" or r.get("peak_counter_reset_after_table"):
        return r["peak_mb"]
    if r.get("response_table_computed") or r.get("response_table_s", 0.0) > 5.0:
        return None
    return r["peak_mb"]


def main() -> None:
    every = [json.loads(line) for line in open(sys.argv[1])]
    out_dir = Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    latest = {}
    for r in every:
        latest[(r["prototype"], r["network"], r["preset"], r["layers"], r["seed"])] = r
    rows = [r for r in latest.values() if r["ok"]]
    numbers: dict = {"runs_ok": len(rows), "runs_failed": [k for k, r in latest.items() if not r["ok"]]}
    for prototype in ("physics", "export"):
        groups = defaultdict(list)
        for r in rows:
            if r["prototype"] == prototype and r["layers"] == "design" and not r["network"].startswith("standin"):
                groups[(field_of(r["network"]), r["preset"])].append(r)
        deep = "deep_complex" if prototype == "physics" else "deep"
        below_key = "share_of_segments_below_volume" if prototype == "physics" else "share_of_segments_below_slabs"
        lines = []
        if prototype == "physics":
            lines.append("| field | preset | runs | segments in field (thousand) | acquisition CPU s | labels CPU s | peak GB | mean grey: superficial / deep complex / all | segments below the volume |")
            lines.append("|---|---|---|---|---|---|---|---|---|")
        else:
            lines.append("| field | preset | runs | segments in field (thousand) | scene CPU s | acquisition CPU s | labels CPU s | peak GB | mean grey: superficial / deep / all | segments below both slabs |")
            lines.append("|---|---|---|---|---|---|---|---|---|---|")
        for (field, preset), rs in sorted(groups.items(), key=lambda kv: (ORDER[kv[0][0]], kv[0][1])):
            grey = " / ".join(f"{np.mean([r['pictures'][s]['mean'] for r in rs]):.0f}" for s in ("superficial", deep, "all"))
            peaks = [clean_peak(r) for r in rs]
            cells = [FIELD[field], preset, str(len(rs)), span([r["segments_in_field"] for r in rs], 0, 0.001)]
            if prototype == "export":
                cells.append(span([r["scene_cpu_s"] for r in rs]))
            cells += [span([r["render_cpu_s"] for r in rs]), span([r["labels_cpu_s"] for r in rs]), span(peaks, 2, 0.001), grey, span([r.get(below_key) for r in rs], 3)]
            lines.append("| " + " | ".join(cells) + " |")
            numbers[f"{prototype}|{field}|{preset}"] = {
                "runs": len(rs), "networks": [r["network"] for r in rs], "segments_in_field": [r["segments_in_field"] for r in rs],
                "scene_cpu_s": [r.get("scene_cpu_s") for r in rs], "render_cpu_s": [r["render_cpu_s"] for r in rs], "labels_cpu_s": [r["labels_cpu_s"] for r in rs],
                "render_s": [r["render_s"] for r in rs], "labels_s": [r["labels_s"] for r in rs], "peak_mb_clean": peaks, "peak_mb": [r["peak_mb"] for r in rs],
                "response_table": [(r.get("response_table_computed"), r.get("response_table_cpu_s"), r.get("response_table_peak_mb")) for r in rs],
                "below": [r.get(below_key) for r in rs], "load_start": [r["load_start"] for r in rs],
                "mean_grey": {s: [r["pictures"][s]["mean"] for r in rs] for s in ("superficial", deep, "all")},
                "share_zero": {s: [r["pictures"][s]["share_0"] for r in rs] for s in ("superficial", deep, "all")},
            }  # fmt: skip
        (out_dir / f"matrix_{prototype}.md").write_text("\n".join(lines) + "\n")
    others = [r for r in rows if r["layers"] != "design" or r["network"].startswith("standin")]
    for prototype in ("physics", "export"):
        if prototype == "physics":
            lines = ["| network | preset | segments in field (thousand) | acquisition CPU s | labels CPU s | peak GB | mean grey: superficial / deep complex / all | segments below the volume |", "|---|---|---|---|---|---|---|---|"]
        else:
            lines = ["| network | preset | segments in field (thousand) | scene CPU s | acquisition CPU s | labels CPU s | peak GB | mean grey: superficial / deep / all | segments below both slabs |", "|---|---|---|---|---|---|---|---|---|"]
        for r in sorted((r for r in others if r["prototype"] == prototype), key=lambda r: (r["network"].startswith("standin"), r["network"], r["preset"])):
            deep = "deep_complex" if prototype == "physics" else "deep"
            grey = " / ".join(f"{r['pictures'][s]['mean']:.0f}" for s in ("superficial", deep, "all"))
            below = r.get("share_of_segments_below_volume", r.get("share_of_segments_below_slabs"))
            peak = clean_peak(r)
            cells = [r["network"], r["preset"], f"{r['segments_in_field'] / 1000:.0f}"]
            if prototype == "export":
                cells.append(f"{r['scene_cpu_s']:.1f}")
            cells += [f"{r['render_cpu_s']:.1f}", f"{r['labels_cpu_s']:.1f}", "-" if peak is None else format(peak / 1000, ".2f"), grey, f"{below:.3f}"]
            lines.append("| " + " | ".join(cells) + " |")
            numbers[f"asis|{prototype}|{r['network']}|{r['preset']}"] = {"render_cpu_s": r["render_cpu_s"], "labels_cpu_s": r["labels_cpu_s"], "peak_mb": peak, "below": below, "mean_grey": {s: r["pictures"][s]["mean"] for s in ("superficial", deep, "all")}, "share_zero": {s: r["pictures"][s]["share_0"] for s in ("superficial", deep, "all")}, "segments_in_field": r["segments_in_field"]}
        (out_dir / f"asis_{prototype}.md").write_text("\n".join(lines) + "\n")
    numbers["load_range"] = [min(r["load_start"] for r in rows), max(r["load_start"] for r in rows)]
    (out_dir / "numbers.json").write_text(json.dumps(numbers, indent=1, default=float))
    for name in ("matrix_physics.md", "matrix_export.md", "asis_physics.md", "asis_export.md"):
        print(f"--- {name}")
        print((out_dir / name).read_text())
    print("load", numbers["load_range"], "ok", numbers["runs_ok"], "failed", numbers["runs_failed"])


if __name__ == "__main__":
    main()
