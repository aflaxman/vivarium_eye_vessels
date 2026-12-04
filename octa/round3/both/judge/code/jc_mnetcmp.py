"""(second agent) The rows of the second judge of round 3 (measure_net.py: basic, nasal, wiring) for one field in several states, side by side:
the bed of the nerve fibre layer, its links, the superficial bed, vessels that pass through each other.   python jc_mnetcmp.py EYE [STATES]"""
import json, sys
from pathlib import Path
J = Path(__file__).resolve().parent.parent
eye = sys.argv[1]
states = sys.argv[2].split(",") if len(sys.argv) > 2 else ["A", "F", "G", "H"]
recs = {}
for st in states:
    p = J / "rec" / "mnet" / f"{st}_e{eye}_m4.json"
    if p.exists():
        recs[st] = json.load(open(p))
states = [s for s in states if s in recs]
def g(r, *keys):
    for k in keys:
        if r is None:
            return None
        r = r.get(k) if isinstance(r, dict) else None
    return r
def f(v, d=2):
    return "-" if v is None else (f"{v:.{d}f}" if isinstance(v, float) else str(v))
rows = [
    ("nasal window 1 x 1 mm at (2, 0): bed 0, mm/mm2", lambda r: g(r, "nasal", "1mm", "beds", "nerve fibre layer", "capillaries_by_label_mm_per_mm2")),
    ("   lumen of bed 0, um: mean", lambda r: g(r, "nasal", "1mm", "beds", "nerve fibre layer", "lumen_um_capillaries_by_calibre", "mean")),
    ("   lumen of bed 0, um: SD", lambda r: g(r, "nasal", "1mm", "beds", "nerve fibre layer", "lumen_um_capillaries_by_calibre", "sd")),
    ("   superficial bed, mm/mm2", lambda r: g(r, "nasal", "1mm", "beds", "superficial", "capillaries_by_label_mm_per_mm2")),
    ("   vessels between beds (links of bed 0 among them), mm/mm2", lambda r: g(r, "nasal", "1mm", "beds", "connecting", "all_vessels_not_drawn_mm_per_mm2")),
    ("   loops of bed 0 (between centre lines): number", lambda r: g(r, "nasal", "loops_1mm", "nerve fibre layer", "between_centrelines", "loops")),
    ("   loops of bed 0: mean area, um2", lambda r: g(r, "nasal", "loops_1mm", "nerve fibre layer", "between_centrelines", "mean_um2")),
    ("   loops of bed 0: median area, um2", lambda r: g(r, "nasal", "loops_1mm", "nerve fibre layer", "between_centrelines", "median_um2")),
    ("   bed 0: share of the window in closed loops", lambda r: g(r, "nasal", "loops_1mm", "nerve fibre layer", "between_centrelines", "share_of_window_in_closed_loops")),
    ("   bed 0: closedness (round 1's rule)", lambda r: g(r, "nasal", "loops_1mm", "nerve fibre layer", "round1_rule_between_centrelines", "closedness")),
    ("   loops of bed 0: length over width, median", lambda r: g(r, "nasal", "loops_1mm", "nerve fibre layer", "between_centrelines", "length_over_width_median")),
    ("   loops of the superficial bed: number", lambda r: g(r, "nasal", "loops_1mm", "superficial", "between_centrelines", "loops")),
    ("   loops of the superficial bed: mean area, um2", lambda r: g(r, "nasal", "loops_1mm", "superficial", "between_centrelines", "mean_um2")),
    ("   superficial bed: closedness (round 1's rule)", lambda r: g(r, "nasal", "loops_1mm", "superficial", "round1_rule_between_centrelines", "closedness")),
    ("ring 0.5 to 1.4 mm: bed 0, mm/mm2", lambda r: g(r, "basic", "parafoveal_ring_0.5_to_1.4mm", "beds", "nerve fibre layer", "capillaries_by_label_mm_per_mm2")),
    ("   superficial bed, mm/mm2", lambda r: g(r, "basic", "parafoveal_ring_0.5_to_1.4mm", "beds", "superficial", "capillaries_by_label_mm_per_mm2")),
    ("   links of bed 0 (role 11), mm/mm2", lambda r: g(r, "basic", "by_role (ring)", "capillary between the nerve fibre bed and the superficial bed", "mm_per_mm2")),
    ("   precapillary arterioles (role 1), mm/mm2", lambda r: g(r, "basic", "by_role (ring)", "precapillary arteriole", "mm_per_mm2")),
    ("   postcapillary venules (role 2), mm/mm2", lambda r: g(r, "basic", "by_role (ring)", "postcapillary venule", "mm_per_mm2")),
    ("vessels that pass through each other: bed 0 x bed 0, at one depth", lambda r: g(r, "wiring", "crossings_without_a_junction", "pairs", "nerve fibre bed x nerve fibre bed", "at_one_depth")),
    ("   bed 0 x superficial bed", lambda r: g(r, "wiring", "crossings_without_a_junction", "pairs", "nerve fibre bed x superficial bed", "at_one_depth")),
    ("   bed 0 x vessel between beds", lambda r: g(r, "wiring", "crossings_without_a_junction", "pairs", "nerve fibre bed x vessel between beds", "at_one_depth")),
    ("   bed 0 x drawn artery; x drawn vein", lambda r: f"{g(r, 'wiring', 'crossings_without_a_junction', 'pairs', 'nerve fibre bed x drawn artery', 'at_one_depth')}; {g(r, 'wiring', 'crossings_without_a_junction', 'pairs', 'nerve fibre bed x drawn vein', 'at_one_depth')}"),
    ("   superficial bed x vessel between beds", lambda r: g(r, "wiring", "crossings_without_a_junction", "pairs", "superficial bed x vessel between beds", "at_one_depth")),
    ("   vessel between beds x vessel between beds", lambda r: g(r, "wiring", "crossings_without_a_junction", "pairs", "vessel between beds x vessel between beds", "at_one_depth")),
    ("   all vessels not drawn, at one depth, per mm2", lambda r: g(r, "wiring", "crossings_without_a_junction", "vessels_not_drawn_at_one_depth_per_mm2")),
    ("lumens side by side: share of the length not drawn", lambda r: g(r, "wiring", "lumens_side_by_side", "share_of_the_length_not_drawn (any of the three)")),
    ("   bed 0 with bed 0, mm/mm2", lambda r: g(r, "wiring", "lumens_side_by_side", "same_bed_by_bed_mm_per_mm2", "nerve fibre layer")),
    ("on no way, field proper (vessels)", lambda r: g(r, "wiring", "both_sides", "on_no_way_from_an_artery_to_a_vein")),
    ("blind ends in the field proper", lambda r: g(r, "wiring", "ends_and_islands", "blind_ends_of_vessels_not_drawn_in_the_field_proper")),
    ("bare tips of drawn vessels in the field proper", lambda r: g(r, "wiring", "ends_and_islands", "tips_of_drawn_vessels_with_nothing_at_the_tip_in_the_field_proper")),
    ("islands, certain", lambda r: g(r, "wiring", "ends_and_islands", "islands (parts without a drawn vessel)", "certain (no cut end)")),
    ("superficial bed: share in its largest connected part", lambda r: g(r, "wiring", "ends_and_islands", "share_of_a_bed_in_its_largest_connected_part (the bed's own vessels, field proper)", "superficial")),
]
print(f"| eye {eye}, 4 mm about (0.5, 0) | " + " | ".join(states) + " |")
print("|---|" + "---|" * len(states))
for name, fn in rows:
    vals = []
    for st in states:
        try:
            v = fn(recs[st])
        except Exception:
            v = None
        vals.append(f(v, 3) if isinstance(v, float) and abs(v) < 10 else f(v, 1) if isinstance(v, float) else f(v))
    print(f"| {name} | " + " | ".join(vals) + " |")
# the build records: tips
for st in states:
    p = J / "rec" / "mnet" / f"{st}_e{eye}_m4.build.json"
    if p.exists():
        b = json.load(open(p)); w = b["wiring"]; t = b.get("nfl_tips") or {}
        if st == states[0]:
            print()
        print(f"- {st}, eye {eye}: tips bare when the pattern ties {w.get('tips_bare')}, tied {w.get('tips_tied')}, left {w.get('tips_left_bare')}; the bed: bare when it is laid {t.get('bare_tips_in_the_built_box')}, given a tie {t.get('tips_given_a_tie')}, left bare {t.get('tips_left_bare_in_the_built_box')}; taken out of what is saved {w.get('taken_out_of_what_is_saved_mm'):.2f} mm; of the bed taken by the removal {round(((w.get('bed0_in_the_graph') or {}).get('of_these_taken_out') or {}).get('mm') or 0.0, 2)} mm; {b['seconds_make']} s, {b['peak_memory_mb']} MB")
