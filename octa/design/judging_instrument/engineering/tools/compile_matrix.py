"""Tables of the run matrix for the report (markdown on stdout, numbers to OUT.json).

    python -I -B compile_matrix.py RUNS.jsonl OUT.json
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

FIELD = {"fovea3": "fovea, 3 mm", "fovea6": "fovea, 6 mm", "temporal3": "6 mm temporal superior, 3 mm", "disc4p5": "disc"}
EXPECTED_PX = {"angiovue_3mm": 304, "triton_3mm": 320, "plex_3mm": 300, "angiovue_6mm": 400, "triton_6mm": 320, "plex_6mm": 500, "angiovue_4p5mm": 400, "triton_4p5mm": 320}


def field_of(network: str) -> str:
    return network.split("_", 1)[1].rstrip("b")


def main() -> None:
    every = [json.loads(line) for line in open(sys.argv[1])]
    latest = {}
    for r in every:  # a run made again replaces the earlier record (growth networks: depths without `lowered`)
        latest[(r["prototype"], r["network"], r["preset"], r["layers"], r["seed"])] = r
    rows = list(latest.values())
    out: dict = {"runs": len(rows), "failed": [r for r in rows if not r["ok"]]}
    problems = []
    for r in rows:
        if not r["ok"]:
            problems.append(f"{r['prototype']} {r['network']} {r['preset']} ({r['layers']}): {r['error']}")
            continue
        for slab, p in r["pictures"].items():
            want = EXPECTED_PX[r["preset"]]
            if p["shape"] != [want, want] or p["dtype"] != "uint8" or not p["finite"]:
                problems.append(f"{r['prototype']} {r['network']} {r['preset']} {slab}: shape {p['shape']} dtype {p['dtype']} finite {p['finite']}")
            if p["mean"] < 3.0 or p["share_0"] > 0.9:
                problems.append(f"{r['prototype']} {r['network']} {r['preset']} ({r['layers']}) {slab}: empty or nearly empty (mean grey {p['mean']:.1f}, share of zeros {p['share_0']:.2f})")
            if p["share_255"] > 0.2:
                problems.append(f"{r['prototype']} {r['network']} {r['preset']} ({r['layers']}) {slab}: {p['share_255']:.2f} of the pixels at 255")
        if not all(r["linear_finite"].values()):
            problems.append(f"{r['prototype']} {r['network']} {r['preset']}: a linear array is not finite")
    out["problems"] = problems
    groups = defaultdict(list)
    for r in rows:
        if r["ok"] and r["layers"] == "design" and not r["network"].startswith("standin"):
            groups[(r["prototype"], field_of(r["network"]), r["preset"])].append(r)
    table = []
    print("| prototype | field | preset | runs | segments in field (thousand) | scene s | acquisition s (CPU s) | labels s (CPU s) | peak GB | load | mean grey: superficial / deep / all | share of zeros: superficial / deep |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    order = {"fovea3": 0, "temporal3": 1, "fovea6": 2, "disc4p5": 3}
    for (prototype, field, preset), rs in sorted(groups.items(), key=lambda kv: (kv[0][0], order[kv[0][1]], kv[0][2])):
        def rng(key: str, scale: float = 1.0, digits: int = 1) -> str:
            v = [r[key] * scale for r in rs if key in r]
            if not v:
                return "-"
            return f"{min(v):.{digits}f} to {max(v):.{digits}f}" if max(v) - min(v) > 10 ** (-digits) else f"{v[0]:.{digits}f}"
        deep = "deep_complex" if prototype == "physics" else "deep"
        grey = " / ".join(f"{np.mean([r['pictures'][s]['mean'] for r in rs]):.0f}" for s in ("superficial", deep, "all"))
        zeros = " / ".join(f"{np.mean([r['pictures'][s]['share_0'] for r in rs]):.2f}" for s in ("superficial", deep))
        entry = {
            "prototype": prototype, "field": field, "preset": preset, "runs": len(rs),
            "segments_k": [min(r["segments_in_field"] for r in rs) / 1000, max(r["segments_in_field"] for r in rs) / 1000],
            "scene_s": [r.get("scene_s") for r in rs], "render_s": [r["render_s"] for r in rs], "render_cpu_s": [r["render_cpu_s"] for r in rs],
            "labels_s": [r["labels_s"] for r in rs], "labels_cpu_s": [r["labels_cpu_s"] for r in rs], "peak_mb": [r["peak_mb"] for r in rs],
            "response_table_s": [r.get("response_table_s") for r in rs], "below_volume": [r.get("share_of_segments_below_volume", r.get("share_of_segments_below_slabs")) for r in rs],
        }  # fmt: skip
        table.append(entry)
        print(f"| {prototype} | {FIELD[field]} | {preset} | {len(rs)} | {rng('segments_in_field', 0.001, 0)} | {rng('scene_s')} | {rng('render_s')} ({rng('render_cpu_s')}) | {rng('labels_s')} ({rng('labels_cpu_s')}) | {rng('peak_mb', 0.001, 2)} | {rng('load_start')} | {grey} | {zeros} |")
    out["table"] = table
    print()
    print("Problems found by the checks (finite, 8 bit, device size, no empty slab, not saturated):")
    for p in problems or ["none"]:
        print("-", p)
    others = [r for r in rows if r["ok"] and (r["layers"] != "design" or r["network"].startswith("standin"))]
    if others:
        print()
        print("| prototype | network | preset | layers | segments (thousand) | scene s | acquisition s (CPU s) | labels s (CPU s) | peak GB | mean grey: superficial / deep / all |")
        print("|---|---|---|---|---|---|---|---|---|---|")
        for r in others:
            deep = "deep_complex" if r["prototype"] == "physics" else "deep"
            grey = " / ".join(f"{r['pictures'][s]['mean']:.0f}" for s in ("superficial", deep, "all"))
            scene = f"{r['scene_s']:.1f}" if "scene_s" in r else "-"
            print(f"| {r['prototype']} | {r['network']} | {r['preset']} | {r['layers']} | {r['segments_in_field'] / 1000:.0f} | {scene} | {r['render_s']:.1f} ({r['render_cpu_s']:.1f}) | {r['labels_s']:.1f} ({r['labels_cpu_s']:.1f}) | {r['peak_mb'] / 1000:.2f} | {grey} |")
    Path(sys.argv[2]).write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
