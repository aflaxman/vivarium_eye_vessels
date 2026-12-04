"""Numbers of the prose of the answer that no table carries, from the results of the eyes (results_dev.json,
results_judge.json as code/tables.py wrote them, and work/measure/).   -> work/facts.json, printed
"""
import json

import numpy as np

from common import DEV, JUDGE, WORK

out: dict = {}
for which, seeds in (("dev", DEV), ("judge", JUDGE)):
    d: dict = {}
    for name in ("S", "S0", "Bm", "B0", "Bs"):
        ms = []
        for s in seeds:
            path = WORK / "measure" / f"{s}__{name}.json"
            if path.exists():
                ms.append(json.loads(path.read_text()))
        if not ms:
            continue
        h = [m["held"] for m in ms]
        whole = lambda key: sum(x["whole_eye"][key] for x in h)  # noqa: E731
        r: dict = dict(
            eyes=len(ms),
            held_channels_whole_eye=whole("channels"),
            held_same_parent_whole_eye=whole("same_parent"),
            held_flow_to_the_bit_whole_eye=whole("flow_to_the_bit"),
            held_flow_within_1e9_whole_eye=whole("flow_within_1e-9"),
            held_largest_relative_change=max(x["held_flow_largest_relative_change_whole_eye"] for x in h),
            held_least_flow_ratio_within_reach=min(x["held_least_flow_ratio_within_2.4"] for x in h),
            new_photo_whole_eye=whole("new_photo"),
            new_photo_beyond_reach=sum(x["2.4_to_4"]["new_photo"] + x["beyond_4"]["new_photo"] for x in h),
            below_photo_beyond_reach=sum(x["2.4_to_4"]["below_photo"] + x["beyond_4"]["below_photo"] for x in h),
            other_parent_beyond_reach=sum(x["2.4_to_4"]["other_parent_all_channels"] + x["beyond_4"]["other_parent_all_channels"] for x in h),
            other_parent_held_eyes=[m["seed"] for m, x in zip(ms, h) if x["whole_eye"]["same_parent"] != x["whole_eye"]["channels"]],
            channels_with_other_flow_2p4_to_4=sum(x["2.4_to_4"]["other_flow_all_channels"] for x in h),
            channels_with_other_flow_beyond_4=sum(x["beyond_4"]["other_flow_all_channels"] for x in h),
            farthest_site_with_other_parent=max(max(x["farthest_site_with_other_parent_mm_a"] or 0, x["farthest_site_with_other_parent_mm_v"] or 0) for x in h),
            farthest_row_with_flow_off_by_1pct=[
                float(np.min([max(x["farthest_row_with_flow_off_by_1pct_mm_a"] or 0, x["farthest_row_with_flow_off_by_1pct_mm_v"] or 0) for x in h])),
                float(np.max([max(x["farthest_row_with_flow_off_by_1pct_mm_a"] or 0, x["farthest_row_with_flow_off_by_1pct_mm_v"] or 0) for x in h])),
            ],
            new_photo_largest_flow=max(max(x["new_photo_largest_flow_a"] or 0, x["new_photo_largest_flow_v"] or 0) for x in h),
            thin_sites_with_other_parent_within_reach_per_eye=float(np.mean([x["within_2.4"]["other_parent_all_channels"] for x in h])),
            largest_move_beyond_4mm_um=float(max(m["table_moves"]["beyond_4"]["largest_move_um"] for m in ms)),
            largest_move_2p4_to_4mm_um=float(max(m["table_moves"]["2.4_to_4"]["largest_move_um"] for m in ms)),
            nodes_mean=float(np.mean([m["nodes"] for m in ms])),
            length_mm_mean=float(np.mean([m["invariants"]["length_mm"] for m in ms])),
            shared_edges_left=[(m["seed"], m["invariants"]["shared_edges_left_engine"]) for m in ms if m["invariants"]["shared_edges_left_engine"]],
            seconds_closing_mean=float(np.mean([m["stage"]["seconds_closing"] for m in ms])),
            widest_within_0p8_ratio_to_U_max=None,
            along_zone_ge25_mm_mean=float(np.mean([m["strange"]["along_zone_mm_ge25"] for m in ms])),
            side_by_side_0p8_to_1p5_mean=float(np.mean([m["strange"]["side_by_side_mm_0.8_to_1.5"] for m in ms])),
            doubling_back_0p8_to_1p5_max=float(np.max([m["strange"]["doubling_back_mm_0.8_to_1.5"] for m in ms])),
            widest_end_0p8_to_1p5_max=float(np.max([m["strange"]["widest_end_um_0.8_to_1.5"] for m in ms])),
            gap_max_mean=float(np.mean([m["density"]["gap_max_mm"] for m in ms])),
            gap_max_worst=float(np.max([m["density"]["gap_max_mm"] for m in ms])),
            largest_void_0p8_to_1p5_worst=float(np.max([m["density"]["largest_void_mm_0.8_to_1.5"] for m in ms])),
            ge20_density_0p8_to_1p5=float(np.mean([m["density"]["mm_per_mm2_ge20_0.8_to_1.5"] for m in ms])),
            lt15_density_0p8_to_1p5=float(np.mean([m["density"]["mm_per_mm2_lt15_0.8_to_1.5"] for m in ms])),
        )
        us = [json.loads((WORK / "measure" / f"{m['seed']}__U.json").read_text()) for m in ms]
        r["widest_within_0p8_ratio_to_U_max"] = float(max(m["tail"]["widest_within_0.8_um"] / u["tail"]["widest_within_0.8_um"] for m, u in zip(ms, us)))
        r["nearest_40_same_as_U_within_0p01"] = int(sum(abs((m["tail"]["nearest_ge40_mm"] or 9) - (u["tail"]["nearest_ge40_mm"] or 9)) <= 0.01 for m, u in zip(ms, us)))
        r["nearest_40_largest_difference_from_U"] = float(max(abs((m["tail"]["nearest_ge40_mm"] or 9) - (u["tail"]["nearest_ge40_mm"] or 9)) for m, u in zip(ms, us)))
        r["card40_largest_difference_from_U"] = float(max(abs(m["card"]["fovea_to_vessel_gt40um_dfd"] - u["card"]["fovea_to_vessel_gt40um_dfd"]) for m, u in zip(ms, us)))
        r["U"] = dict(
            nodes_mean=float(np.mean([u["nodes"] for u in us])),
            length_mm_mean=float(np.mean([u["invariants"]["length_mm"] for u in us])),
            along_zone_ge25_mm_mean=float(np.mean([u["strange"]["along_zone_mm_ge25"] for u in us])),
            side_by_side_0p8_to_1p5_mean=float(np.mean([u["strange"]["side_by_side_mm_0.8_to_1.5"] for u in us])),
            gap_max_mean=float(np.mean([u["density"]["gap_max_mm"] for u in us])),
            gap_max_worst=float(np.max([u["density"]["gap_max_mm"] for u in us])),
            largest_void_0p8_to_1p5_worst=float(np.max([u["density"]["largest_void_mm_0.8_to_1.5"] for u in us])),
            ge20_density_0p8_to_1p5=float(np.mean([u["density"]["mm_per_mm2_ge20_0.8_to_1.5"] for u in us])),
            lt15_density_0p8_to_1p5=float(np.mean([u["density"]["mm_per_mm2_lt15_0.8_to_1.5"] for u in us])),
            seconds_development_mean=float(np.mean([json.loads((WORK / "digests" / f"{u['seed']}__U__snap.json").read_text())["meta"]["seconds_development"] for u in us])),
        )
        d[name] = r
    out[which] = d
(WORK / "facts.json").write_text(json.dumps(out, indent=1))
for which, d in out.items():
    for name, r in d.items():
        print(which, name, json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k != "U"}))
    print(which, "U", json.dumps({k: round(v, 4) for k, v in d["Bm"]["U"].items()}))
