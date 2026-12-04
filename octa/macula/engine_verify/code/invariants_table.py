"""Tables of work/invariants/*.json -> work/invariants.md (printed too)."""
import json

from common import EYES, WORK

eyes = [e for e in EYES if (WORK / "invariants" / f"{e}.json").exists()]
R = {e: json.loads((WORK / "invariants" / f"{e}.json").read_text()) for e in eyes}
lines = ["# The invariants of the package, unchanged eye and best variant (my own checks)", ""]
lines += [
    "## Per eye and variant",
    "",
    "| eye | variant | steps | nodes | roots a/v (state) | attached sites not reaching the root | channels that are no mesh edge | flow against my own sum, largest relative error a/v | venous vessels in an arterial vessel's edge: mine / engine's | table: roots a/v | rows not reaching the root | wider than parent | same flow, other radius | radius falls where flow rises | crossings of own type a/v | site rows with another flow than the state |",
    "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
]
for e in eyes:
    for mode in ("base", "best"):
        r = R[e][mode]
        s, t, m = r["state"], r["table"], r["meta"]
        not_reach = sum(0 if s[k]["every_attached_site_reaches_the_root"] else 1 for k in "av")
        lines.append(
            f"| {e} | {'unchanged' if mode == 'base' else 'best'} | {m['steps']} | {m['nodes']} | {s['a']['roots']}/{s['v']['roots']} | {not_reach} | "
            f"{s['a']['channels_that_are_no_mesh_edge'] + s['v']['channels_that_are_no_mesh_edge']} | {s['a']['flow_max_rel_error']:.1e}/{s['v']['flow_max_rel_error']:.1e} | "
            f"{s['shared_edges_my_count']} / {m['shared_edges_left']} | {t['a']['roots']}/{t['v']['roots']} | {t['a']['rows_that_do_not_reach_the_root'] + t['v']['rows_that_do_not_reach_the_root']} | "
            f"{t['wider_than_parent']} | {t['a']['same_flow_other_radius'] + t['v']['same_flow_other_radius']} | {t['a']['radius_falls_where_flow_rises'] + t['v']['radius_falls_where_flow_rises']} | "
            f"{t['a']['proper_crossings_of_own_type']}/{t['v']['proper_crossings_of_own_type']} | {t['a']['site_rows_with_other_flow_than_the_state'] + t['v']['site_rows_with_other_flow_than_the_state']} |"
        )
lines += [
    "",
    "## The stage: what is held, what moves, how far",
    "",
    "| eye | same trees when _finish begins | channels of 0.485 mm2 and more when the stage begins (a + v) | same parent when the stage ends | same parent at the end of development | moved by the stage a/v | farthest site the stage moves (mm) | moved by the engine's closing step after the stage (of them held) | shared edges when the stage begins / ends / left | rounds: moved in the first a/v, last round with a move a/v |",
    "|---|---|---|---|---|---|---|---|---|---|",
]
tot = dict(held=0, kept_stage=0, kept_end=0)
for e in eyes:
    b, m = R[e]["between"], R[e]["best"]["meta"]
    moved = m["refine_moved"]
    last = lambda v: max([i + 1 for i, n in enumerate(v) if n] or [0])  # noqa: E731
    far = max([x for x in (b["a"]["moved_in_the_stage_farthest_mm"], b["v"]["moved_in_the_stage_farthest_mm"]) if x is not None] or [float("nan")])
    after = b["a"]["moved_by_the_closing_step_after_the_stage"] + b["v"]["moved_by_the_closing_step_after_the_stage"]
    after_held = b["a"]["of_them_held"] + b["v"]["of_them_held"]
    tot["held"] += b["held_channels_both_systems"]; tot["kept_stage"] += b["held_same_parent_at_end_of_stage"]; tot["kept_end"] += b["held_same_parent_at_end_of_development"]
    lines.append(
        f"| {e} | {b['same_trees_when_finish_begins']} | {b['held_channels_both_systems']} | {b['held_same_parent_at_end_of_stage']} | {b['held_same_parent_at_end_of_development']} | "
        f"{b['a']['moved_in_the_stage']}/{b['v']['moved_in_the_stage']} | {far:.4f} | {after} ({after_held}) | {m['shared_at_stage_begin']} / {m['shared_at_stage_end']} / {m['shared_edges_left']} | "
        f"{moved['1'][0]}/{moved['2'][0]}, {last(moved['1'])}/{last(moved['2'])} of {len(moved['1'])} |"
    )
lines += ["", f"All eyes: {tot['held']} held channels, {tot['kept_stage']} with the same parent when the stage ends, {tot['kept_end']} at the end of development.", ""]
lines += [
    "## Against the unchanged eye at the end of development: where anything changes",
    "",
    "| eye | sites with another parent a/v | farthest (mm) | beyond 2.4 mm | sites with another flow a/v | farthest (mm) a/v | another flow beyond 4 mm a/v | largest change of the lumen of a row beyond 2.4 mm a/v | beyond 4 mm a/v | farthest row whose lumen changes by more than 1 % / 5 % / 10 % (mm) |",
    "|---|---|---|---|---|---|---|---|---|---|",
]
for e in eyes:
    b = R[e]["between"]
    a, v = b["a"], b["v"]
    fmt = lambda x: "none" if x is None else f"{x:.3f}"  # noqa: E731
    mx = lambda k: max([x for x in (a[k], v[k]) if x is not None] or [float("nan")])  # noqa: E731
    lines.append(
        f"| {e} | {a['other_parent_than_unchanged_eye']}/{v['other_parent_than_unchanged_eye']} | {mx('other_parent_farthest_mm'):.4f} | {a['other_parent_beyond_reach'] + v['other_parent_beyond_reach']} | "
        f"{a['other_flow']}/{v['other_flow']} | {fmt(a['other_flow_farthest_mm'])}/{fmt(v['other_flow_farthest_mm'])} | {a['other_flow_beyond_4mm']}/{v['other_flow_beyond_4mm']} | "
        f"{fmt(a['lumen_rel_change_max_beyond_reach_rows'])}/{fmt(v['lumen_rel_change_max_beyond_reach_rows'])} | {fmt(a['lumen_rel_change_max_beyond_4mm_rows'])}/{fmt(v['lumen_rel_change_max_beyond_4mm_rows'])} | "
        f"{mx('lumen_of_a_row_changes_over_0.01_farthest_mm'):.2f} / {mx('lumen_of_a_row_changes_over_0.05_farthest_mm'):.2f} / {mx('lumen_of_a_row_changes_over_0.1_farthest_mm'):.2f} |"
    )
lines += [
    "",
    "## The vessels a photograph shows (0.485 mm2 and more in the unchanged eye), both systems, by distance from the fovea",
    "",
    "| eye | zone | such channels | same parent | still 0.485 mm2 and more | under half their flow | no row of the table any more (under 0.07 mm2) | least flow, variant over unchanged | lumen within 1 % | lumen ratio 5th / 50th / 95th percentile a; v | channels of 0.485 mm2 that only the variant has |",
    "|---|---|---|---|---|---|---|---|---|---|---|",
]
zones = ("within_1.5", "1.5_to_2.4", "2.4_to_4", "beyond_4")
pool = {z: dict(n=0, same=0, still=0, half=0, gone=0, within=0, new=0) for z in zones}
for e in eyes:
    b = R[e]["between"]
    for z in zones:
        a, v = b["a"], b["v"]
        n = a[f"vessels_{z}"] + v[f"vessels_{z}"]
        cell = dict(
            n=n,
            same=a[f"vessels_{z}_same_parent"] + v[f"vessels_{z}_same_parent"],
            still=a[f"vessels_{z}_still_vessel"] + v[f"vessels_{z}_still_vessel"],
            half=a[f"vessels_{z}_under_half_their_flow"] + v[f"vessels_{z}_under_half_their_flow"],
            gone=a[f"vessels_{z}_no_row_any_more"] + v[f"vessels_{z}_no_row_any_more"],
            within=a[f"vessels_{z}_lumen_within_1pct"] + v[f"vessels_{z}_lumen_within_1pct"],
            new=a[f"new_vessels_{z}"] + v[f"new_vessels_{z}"],
        )
        if e in ("6001", "6002", "6003", "6004", "6005", "6006", "6007", "6008", "11", "103", "2001", "7009", "7008", "0"):
            for k in pool[z]:
                pool[z][k] += cell[k]
        least = min([x for x in (a[f"vessels_{z}_least_flow_ratio"], v[f"vessels_{z}_least_flow_ratio"]) if x is not None] or [float("nan")])
        pa, pv = a.get(f"vessels_{z}_lumen_ratio_p5_p50_p95"), v.get(f"vessels_{z}_lumen_ratio_p5_p50_p95")
        pct = lambda p: "-" if p is None else "/".join(f"{x:.2f}" for x in p)  # noqa: E731
        lines.append(f"| {e} | {z} | {n} | {cell['same']} | {cell['still']} | {cell['half']} | {cell['gone']} | {least:.3f} | {cell['within']} | {pct(pa)}; {pct(pv)} | {cell['new']} |")
lines += ["", "Pooled over the fourteen eyes of the default plexus (11, 103, 2001, 6001 to 6008, 7009, 7008, 0):", "", "| zone | such channels | same parent | still 0.485 mm2 and more | under half their flow | no row any more | lumen within 1 % | new vessels |", "|---|---|---|---|---|---|---|---|"]
for z in zones:
    c = pool[z]
    lines.append(f"| {z} | {c['n']} | {c['same']} ({c['same'] / max(c['n'], 1):.4f}) | {c['still']} ({c['still'] / max(c['n'], 1):.3f}) | {c['half']} ({c['half'] / max(c['n'], 1):.3f}) | {c['gone']} ({c['gone'] / max(c['n'], 1):.3f}) | {c['within']} ({c['within'] / max(c['n'], 1):.3f}) | {c['new']} |")
lines += [
    "",
    "## The node tables beyond the reach (rows of tissue sites, matched by system and site)",
    "",
    "| eye | zone | rows in both | same place to the bit | moved by more than 1 um | by more than 10 um | largest shift (um) | same radius to the bit | radius changed by more than 1 % | rows only in the unchanged table (beyond 2.4 mm) / only in the variant's (beyond 2.4 mm) |",
    "|---|---|---|---|---|---|---|---|---|---|",
]
for e in eyes:
    t = R[e]["between"]["node_table"]
    for z in zones:
        lines.append(
            f"| {e} | {z} | {t[f'{z}_rows']} | {t[f'{z}_same_place_to_the_bit']} | {t[f'{z}_moved_over_1um']} | {t[f'{z}_moved_over_10um']} | {(t[f'{z}_shift_max_um'] or 0):.2f} | {t[f'{z}_same_radius_to_the_bit']} | {t[f'{z}_radius_over_1pct']} | "
            + (f"{t['rows_only_unchanged']} ({t['rows_only_unchanged_beyond_reach']}) / {t['rows_only_best']} ({t['rows_only_best_beyond_reach']})" if z == zones[0] else "")
            + " |"
        )
(WORK / "invariants.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
