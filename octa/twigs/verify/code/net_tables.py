"""Short table of verify/work/net_checks_*.json."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
for path in sorted((HERE / "work").glob("net_checks_*.json")):
    r = json.loads(path.read_text())
    A, B, C = r["A"], r["B"], r["C"]
    print(f"=== {r['design']} {r['eye']} {r['rule']}: drawn pieces {r['drawn_pieces']} (off their rows by at most {r['largest_distance_of_a_drawn_piece_from_its_row_mm']:.1e} mm), treated {r['treated_pieces']}")
    lr, rot, tb, ta = A["treated_length_ratio"], A["rotation_of_treated_pieces_deg"], A["turns_before"]["turn_between_two_pieces_deg"], A["turns_after"]["turn_between_two_pieces_deg"]
    print(f"  A  nodes moved {A['nodes_moved_in_the_plane']} (largest {A['largest_move_um']:.1f} um, rms {A['rms_move_um']:.1f}), in depth {A['nodes_moved_in_depth']}; bed changed {A['pieces_bed_changed']}; lumen changed {A['pieces_lumen_changed']}; role pathway {A['role_pathway_pieces']} (pieces below 15 um: {A['pieces_below_15']}); t3 {A['t3']}")
    print(f"     treated pieces: length x {lr['total']:.3f} in all (median {lr['median']:.3f}, 99th percentile {lr['p99']:.2f}, largest {lr['max']:.1f}, least {lr['min']:.2f}; {lr['over_2']} more than doubled, {lr['under_half']} less than half); turned in the plane by {rot['median']:.1f} deg in the median, {rot['p99']:.0f} at the 99th percentile, {rot['max']:.0f} at most; {rot['over_45']} by more than 45, {rot['over_90']} by more than 90")
    print(f"     turns between two consecutive treated pieces over 45 deg: {tb['over_45']} before, {ta['over_45']} after; over 90 deg: {tb['over_90']} before, {ta['over_90']} after (of {tb['n']})")
    print(f"     other pieces whose length changed {A['other_pieces_whose_length_changed']} (their length x {A['other_pieces_length_ratio_total']:.3f}; {A['other_pieces_stretched_over_2']} more than doubled); other pieces under 1 um before / after {A['other_pieces_shorter_than_1um_before_after']}")
    print(f"  B  held nodes {B['held_nodes']}; blood from the held arterial nodes {B['from_arteries_mm3_s'][0]:.5f} -> {B['from_arteries_mm3_s'][1]:.5f} mm3/s (x {B['ratio_from_arteries']:.4f}); unsolved pieces {B['unsolved_pieces']}")
    for bed, e in B["beds"].items():
        print(f"     bed {bed}: capillary flow x {e['flow_ratio']:.4f}; mean speed {e['mean_speed'][0]:.3f} -> {e['mean_speed'][1]:.3f} mm/s, median {e['median_speed'][0]:.3f} -> {e['median_speed'][1]:.3f}; SD over mean {e['sd_over_mean'][0]:.3f} -> {e['sd_over_mean'][1]:.3f}; slow share {e['slow_share'][0]:.3f} -> {e['slow_share'][1]:.3f}; tiles of 0.5 mm: x {e['tile_ratio_min_median_max'][0]:.3f} to {e['tile_ratio_min_median_max'][2]:.3f}")
    print("  C  target (label cut 15 um): before -> after")
    for k in C["before"]:
        b, a = C["before"][k], C["after"][k]
        mark = "" if abs(a - b) < 1e-9 else "   <-- moved"
        print(f"     {k:62s} {b:8.3f} -> {a:8.3f}{mark}")
