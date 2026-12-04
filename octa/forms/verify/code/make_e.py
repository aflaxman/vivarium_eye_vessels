"""The table of section 3.5 of the answer from out/net__DEVICE.json (distance from the real mean in real SDs).
    python make_e.py   -> out/net_table.md
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "out"
ROWS = (("ridge_over_V", "capillary ridges over V", "{:.3f}"), ("ridge_beading_cv", "judge's beading", "{:.3f}"), ("bead_cv", "beading along strands", "{:.3f}"), ("wide_grain_cv", "grain of wide vessels", "{:.3f}"),
        ("V_over_W", "V over W", "{:.3f}"), ("ridge_fwhm_um", "width of ridges (um)", "{:.1f}"), ("cut_15", "cut for 15 mm/mm2 (W)", "{:.3f}"), ("closed_share", "at that cut: closed share", "{:.3f}"),
        ("ends_per_mm", "at that cut: free ends per mm", "{:.1f}"), ("gap_depth", "at that cut: depth of a gap", "{:.3f}"), ("run_weighted_um", "at that cut: run, weighted by length (um)", "{:.0f}"),
        ("largest_piece", "at that cut: share of the largest piece", "{:.3f}"), ("floor_level", "floor level (W)", "{:.3f}"))  # fmt: skip
FORMS = ("all", "vl", "W-D17 pub", "W-I1 pub", "W-D17 fit", "W-I1 fit")
text = []
for device, name in (("triton_3mm", "Triton (real: 36 OCTAGON eyes)"), ("angiovue_3mm", "AngioVue (real: the 30 scans of the ROSE-1 training folder, means and SDs only)")):
    d = json.loads((OUT / f"net__{device}.json").read_text())
    text += [f"**{name}; eyes {', '.join(d['eyes'])}; value and (distance from the real mean in real SDs)**", "", "| statistic | real (SD) | all (version 1) | vl (version 2) | W-D17, published B | W-I1, published B | W-D17, fitted B | W-I1, fitted B |", "|---|---|---|---|---|---|---|---|"]
    for key, label, fmt in ROWS:
        e = d["stats"][key]
        cells = [f"{fmt.format(e[f]['mean'])} ({e[f]['in_sd']:+.1f})" for f in FORMS]
        text.append(f"| {label} | {fmt.format(e['real_mean'])} ({fmt.format(e['real_sd'])}) | " + " | ".join(cells) + " |")
    mine = [f"{d['stats']['my_beading'][f]:.3f}" for f in FORMS]
    text.append("| my beading (no real reference of mine for whole networks) | - | " + " | ".join(mine) + " |")
    text.append("")
(OUT / "net_table.md").write_text("\n".join(text))
print("\n".join(text))
