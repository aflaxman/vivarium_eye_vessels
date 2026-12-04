"""The second judge's rows of the pattern (measure_net.py, parts basic and nasal, unchanged) on the 6 mm fields, by
state: delivered (asis), order B (bedfirst), before (no bed 0, bound 0.5), order A (after). work/mnet_tables.md
python jd_mnetsum.py"""
import json
from pathlib import Path
import numpy as np

J = Path(__file__).resolve().parents[1]
STATES = (("asis", "delivered"), ("bedfirst", "order B"), ("before", "before (no bed 0, 0.5 mm)"), ("after", "order A"))


def get(d, *keys):
    for k in keys:
        if d is None or k not in d:
            return None
        d = d[k]
    return d


ROWS = [
    ("superficial bed, ring 0.5 to 1.4 mm, mm/mm2 (capillaries by calibre)", ("basic", "parafoveal_ring_0.5_to_1.4mm", "beds", "superficial", "capillaries_by_calibre_mm_per_mm2")),
    ("intermediate bed, ring, mm/mm2", ("basic", "parafoveal_ring_0.5_to_1.4mm", "beds", "intermediate", "capillaries_by_calibre_mm_per_mm2")),
    ("deep bed, ring, mm/mm2", ("basic", "parafoveal_ring_0.5_to_1.4mm", "beds", "deep", "capillaries_by_calibre_mm_per_mm2")),
    ("nerve fibre bed, ring, mm/mm2", ("basic", "parafoveal_ring_0.5_to_1.4mm", "beds", "nerve fibre layer", "capillaries_by_calibre_mm_per_mm2")),
    ("vessels between beds, ring, mm/mm2", ("basic", "parafoveal_ring_0.5_to_1.4mm", "beds", "connecting", "capillaries_by_calibre_mm_per_mm2")),
    ("superficial bed over tiles of 0.3 mm of the field: mean mm/mm2", ("basic", "tiles_of_0.3mm", "superficial", "mean_mm_per_mm2")),
    ("superficial bed over tiles of 0.3 mm: SD over mean", ("basic", "tiles_of_0.3mm", "superficial", "sd_over_mean")),
    ("superficial bed over tiles of 0.3 mm: the emptiest tile mm/mm2", ("basic", "tiles_of_0.3mm", "superficial", "least")),
    ("superficial bed over tiles of 0.15 mm: SD over mean", ("basic", "tiles_of_0.15mm", "superficial", "sd_over_mean")),
    ("three beds over tiles of 0.3 mm: SD over mean", ("basic", "tiles_of_0.3mm", "three beds of the inner retina", "sd_over_mean")),
    ("three beds over tiles of 0.3 mm: the emptiest tile mm/mm2", ("basic", "tiles_of_0.3mm", "three beds of the inner retina", "least")),
    ("superficial bed, window of 1 mm at 2 mm nasal, mm/mm2", ("nasal", "1mm", "beds", "superficial", "capillaries_by_calibre_mm_per_mm2")),
    ("loops of the superficial bed at 2 mm nasal, wall to wall (round 1's rule): mean area um2", ("nasal", "loops_1mm", "superficial", "round1_rule_wall_to_wall", "mean_um2")),
    ("the same: closedness", ("nasal", "loops_1mm", "superficial", "round1_rule_wall_to_wall", "closedness")),
    ("loops of the intermediate bed at 2 mm nasal: mean area um2", ("nasal", "loops_1mm", "intermediate", "round1_rule_wall_to_wall", "mean_um2")),
    ("loops of the deep bed at 2 mm nasal: mean area um2", ("nasal", "loops_1mm", "deep", "round1_rule_wall_to_wall", "mean_um2")),
]


def main():
    eyes = sorted(int(p.stem.split("_e")[1].split("_")[0]) for p in (J / "rec" / "mnet").glob("after_e*_f6.json"))
    data = {(v, e): json.loads(p.read_text()) for v, _ in STATES for e in eyes if (p := J / "rec" / "mnet" / f"{v}_e{e}_f6.json").exists()}
    lines = [f"# The second judge's rows of the pattern on the 6 mm fields, {len(eyes)} eyes {eyes}; mean +- SD of the eyes (n)\n", "| row | " + " | ".join(name for _, name in STATES) + " | largest change of one eye, order B to order A | before to order A (the bound alone) |", "|---|" + "---|" * (len(STATES) + 2)]
    out = {}
    for label, keys in ROWS:
        cells, per = [], {}
        for v, name in STATES:
            vals = {e: get(data.get((v, e)), *keys) for e in eyes}
            vals = {e: x for e, x in vals.items() if x is not None}
            per[v] = vals
            cells.append(f"{np.mean(list(vals.values())):.4g} +- {np.std(list(vals.values()), ddof=1) if len(vals) > 1 else 0:.3g} ({len(vals)})" if vals else "-")
        def change(a, b):
            common = [e for e in per[a] if e in per[b]]
            if not common:
                return "-"
            d = {e: per[b][e] - per[a][e] for e in common}
            worst = max(d, key=lambda e: abs(d[e]))
            return f"{d[worst]:+.4g} (eye {worst}); mean {np.mean(list(d.values())):+.4g}"
        lines.append(f"| {label} | " + " | ".join(cells) + f" | {change('bedfirst', 'after')} | {change('before', 'after')} |")
        out[label] = {v: per[v] for v, _ in STATES}
    (J / "work" / "mnet_tables.md").write_text("\n".join(lines) + "\n")
    (J / "work" / "mnet_summary.json").write_text(json.dumps(out, indent=1) + "\n")
    print("\n".join(lines))


main()
