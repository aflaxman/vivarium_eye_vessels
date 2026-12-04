"""One line per network and design from the check files: the sanity table of the report."""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
NAMES = sys.argv[1:] or ["3011_fovea3", "4242_fovea3", "3011_disc4p5", "4242_disc4p5", "3011_off3", "3011_fovea6"]


def r(v, n=3):
    return "-" if v is None else (f"{v:.{n}g}" if isinstance(v, float) else str(v))


rows = []
for design in ("mesh", "units", "growth"):
    for name in NAMES:
        path = HERE / design / "logs" / f"{name}.check.json"
        if not path.exists():
            continue
        c = json.loads(path.read_text())
        num, con, zone, dep, flow, drawn = c["numbers"], c["connection"], c["avascular_zone"], c["depth"], c["flow"], c["drawn_vessels"]
        cr = dep["artery_vein_crossings_in_field"]
        bad_numbers = num["nonfinite_node_values"] + num["nonfinite_radius"] + num["radius_not_positive"] + num["self_loops"] + num["zero_length_segments"] + num["duplicate_segments"] + num["unused_nodes"]
        rows.append(dict(
            design=design, name=name, segments=c["segments"],
            bad_numbers=bad_numbers, zero_len=num["zero_length_segments"], dup=num["duplicate_segments"], selfloop=num["self_loops"],
            longest_piece_um=r(num["longest_capillary_piece_um"]), lumen_min=r(num["capillary_lumen_um"]["min"]), lumen_med=r(num["capillary_lumen_um"]["median"]), lumen_max=r(num["capillary_lumen_um"]["max"]),
            cap_mm_per_mm2=r(num["capillary_length_in_field_mm_per_mm2"]),
            by_bed="/".join(r(num["length_in_field_by_bed_mm_per_mm2"].get(str(k), 0.0)) for k in range(5)),
            art_len=r(num["vessel_length_in_field_by_kind_mm_per_mm2"].get("1")), vein_len=r(num["vessel_length_in_field_by_kind_mm_per_mm2"].get("2")),
            nontable_av_share=r(num["arteries_veins_not_of_node_table_share_of_vessel_length"]),
            drawn_len_ratio_a=r(drawn["artery"]["network_length_in_field_mm"] / max(drawn["artery"]["node_table_length_in_field_mm"], 1e-9), 5),
            drawn_len_ratio_v=r(drawn["vein"]["network_length_in_field_mm"] / max(drawn["vein"]["node_table_length_in_field_mm"], 1e-9), 5),
            drawn_off_um=r(max(drawn["artery"].get("largest_distance_from_node_table_um", 0.0), drawn["vein"].get("largest_distance_from_node_table_um", 0.0))),
            drawn_other_radius=drawn["artery"].get("pieces_with_another_radius", 0) + drawn["vein"].get("pieces_with_another_radius", 0),
            cap_both=r(con["capillary_length_on_artery_and_vein_share"], 6), cap_one=r(con["capillary_length_on_one_system_only_share"]), cap_none=r(con["capillary_length_on_neither_share"]),
            seg_none=con["capillary_segments_on_neither"], seg_one=con["capillary_segments_on_one_only"],
            blind_in_field=con["blind_capillary_ends_in_field"], blind_inside=con["blind_capillary_ends_well_inside"], blind_any_inside=con["blind_ends_of_any_vessel_well_inside"],
            zone_area=r(zone.get("outline_area_mm2")), zone_nodes_inside=zone.get("nodes_more_than_2um_inside_own_outline"), zone_deepest_um=r(zone.get("deepest_inside_own_outline_um")),
            zone_by_kind=json.dumps(zone.get("segments_inside_own_outline_by_kind")), ring_gap_um=json.dumps({k: (round(v) if abs(v) < 1e9 else None) for k, v in (zone.get("innermost_vessel_beyond_own_outline_um_by_10deg") or {}).items()}),
            engine_zone=json.dumps(zone["nodes_inside_engine_zone_by_what"]),
            above_ilm=dep["nodes_whose_lumen_is_above_the_inner_limiting_membrane"], depth_max_um=r(dep["depth_range_um"][1]),
            bed_depth_med="/".join(r(dep["capillary_depth_um_by_bed"].get(str(k), {}).get("median")) for k in range(5)),
            crossings=cr.get("crossings"), cross15=cr.get("between_two_vessels_of_15um_or_more"), a_on_top=r(cr.get("artery_on_top_share")), overlap=cr.get("lumens_overlap"), overlap15=cr.get("lumens_overlap_between_two_of_15um_or_more"),
            min_gap_um=r((cr.get("gap_um") or {}).get("min")), deepest_cross_um=r(cr.get("deepest_lower_vessel_um")),
            no_flow_share=r(flow["capillary_length_in_field_without_flow_value_share"]), zero_flow_share=r(flow["capillary_length_in_field_with_zero_flow_share"]),
            unbalanced=flow["junctions_out_of_balance_by_more_than_1e_6"], junctions=flow["junctions_checked"], imbalance_max=r((flow["junction_imbalance_over_throughput"] or {}).get("max")),
            rbc_speed=r((flow["capillary_red_cell_speed_mm_s"] or {}).get("mean")), rbc_cv=r((flow["capillary_red_cell_speed_mm_s"] or {}).get("sd_over_mean")), flow_pl=r((flow["capillary_flow_pl_s"] or {}).get("mean")),
            slow_share=r(flow["capillary_length_slower_than_0p05_mm_s_share"]), pressure=json.dumps({k: round(v, 1) for k, v in (flow["node_pressure_mmHg"] or {}).items()}),
        ))
keys = [k for k in rows[0] if k not in ("design", "name")]
for key in keys:
    print(f"## {key}")
    for design in ("mesh", "units", "growth"):
        print(f"  {design:7s}", " | ".join(f"{row['name']}={row[key]}" for row in rows if row["design"] == design))
(HERE / "sanity_rows.json").write_text(json.dumps(rows, indent=1) + "\n")
