"""Numbers of the labels on the stand-in networks, beside the same numbers of the public labels.

    python label_stats.py BUILD_DIR
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import interchange as ix
import labels
import measure_render
import octa_instrument as oi


def main() -> None:
    build = Path(sys.argv[1])
    preset = oi.PRESETS["angiovue_3mm"]
    table = labels.response(preset, cache=Path(__file__).resolve().parent / f"response_{preset.name}.json")
    um = 1000.0 * preset.field_mm / preset.export_px
    rows = []
    for eye in ("eye2001_3mm", "eye2003_3mm"):
        nodes, segments, meta = ix.load(measure_render.STANDIN / eye)
        layers = measure_render.standin_layers(meta)
        out = oi.render(nodes, segments, layers, preset, seed=1)
        start = time.time()
        lab = {slab: labels.make(out, layers, preset, slab, meta=meta, table=table) for slab in ("superficial", "deep_complex", "all")}
        seconds = time.time() - start
        sup, both, deep = lab["superficial"], lab["all"], lab["deep_complex"]
        # agreement of the "visible" label with a threshold of the clean picture
        clean = oi.render(nodes, segments, layers, preset, seed=1, strengths=oi.Strengths.clean(), slabs=("superficial",))
        signal = clean["slabs"]["superficial"]["signal"]
        truth = oi.export(signal, oi.replace(preset, display_lo=0.0, display_hi=1.0)) >= 255 * 0.08
        both_mask = sup["visible"] & truth
        rows.append(
            {
                "lumen_share_superficial": float(sup["lumen"].mean() / 255),
                "visible_share_superficial": float(sup["visible"].mean()),
                "visible_dice_with_signal_above_threshold": float(2 * both_mask.sum() / (sup["visible"].sum() + truth.sum())),
                "centreline_mm_per_mm2_superficial": sup["grader_length_mm_per_mm2"],
                "octa500_large_share": float(both["octa500_large"].mean()),
                "octa500_large_mm_per_mm2": both["octa500_large_length_mm_per_mm2"],
                "giarratano_share": float(sup["giarratano_all"].mean()),
                "giarratano_mm_per_mm2": sup["giarratano_all_length_mm_per_mm2"],
                "rose_thick_share": float(sup["rose_thick"].mean()),
                "rose_thick_mm_per_mm2": sup["rose_thick_length_mm_per_mm2"],
                "rose_thin_mm_per_mm2": sup["rose_thin_length_mm_per_mm2"],
                "rose_thin_deep_mm_per_mm2": deep["rose_thin_length_mm_per_mm2"],
                "zone_network_mm2": float(sup["zone_network"].sum() * um**2 / 1e6),
                "zone_graded_superficial_mm2": float(sup["zone_graded"].sum() * um**2 / 1e6),
                "zone_graded_all_mm2": float(both["zone_graded"].sum() * um**2 / 1e6),
                "replica_label_share_deep": float(deep["replica"].mean()),
                "label_seconds_three_slabs": seconds,
            }
        )
    out = {key: float(np.mean([r[key] for r in rows])) for key in rows[0]}
    (build / "label_stats.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
