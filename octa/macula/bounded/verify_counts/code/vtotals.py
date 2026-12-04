"""Totals over the eyes of the check (pooled counts; no means of shares): tables/totals.md"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
FRESH = [3001, 3002, 3003, 3004, 3005, 3006]
JUDGE = [0, 7, 2001, 2004, 2006, 2009, 2011, 103, 104, 108]
NAME = {"S": "S", "S0": "S0", "Bm": "B-", "B0": "B0", "Bs": "B*"}
data = {s: json.loads((HERE / "work" / "measure" / f"{s}.json").read_text()) for s in FRESH + JUDGE}
lines = []
blocks = {}
for label, seeds in (("the six fresh eyes", FRESH), ("the ten judging eyes", JUDGE), ("all sixteen eyes", FRESH + JUDGE)):
    blocks[label] = len(lines)
    lines += [f"**Pooled counts, {label}** (both systems)", "",
              "| | " + " | ".join(NAME.values()) + " |", "|---|" + "---|" * 5]

    def row(text, f):
        lines.append(f"| {text} | " + " | ".join(str(f(v)) for v in NAME) + " |")

    def s(v, *path):
        total = 0
        for seed in seeds:
            rec = data[seed][v]
            for key in path:
                rec = rec[key]
            total += rec
        return total

    def pct(a, b):
        return f"{a} ({100 * a / b:.1f} %)"

    row("held channels within 2.4 mm", lambda v: s(v, "held", "within_2.4", "channels"))
    row("... keep their parent", lambda v: s(v, "held", "within_2.4", "same_parent"))
    row("... flow to within 1e-9", lambda v: pct(s(v, "held", "within_2.4", "flow_1e9"), s(v, "held", "within_2.4", "channels")))
    row("... flow within 1 %", lambda v: pct(s(v, "held", "within_2.4", "within_1pct"), s(v, "held", "within_2.4", "channels")))
    row("... flow within 10 %", lambda v: pct(s(v, "held", "within_2.4", "within_10pct"), s(v, "held", "within_2.4", "channels")))
    row("... fallen below 0.485 mm2", lambda v: pct(s(v, "held", "within_2.4", "below_photo"), s(v, "held", "within_2.4", "channels")))
    row("... fallen below 0.07 mm2 (no row)", lambda v: pct(s(v, "held", "within_2.4", "below_row"), s(v, "held", "within_2.4", "channels")))
    row("channels within 2.4 mm that became photograph-wide", lambda v: s(v, "held", "within_2.4", "new_photo"))
    row("held channels of the whole eye", lambda v: s(v, "held", "whole_eye", "channels"))
    row("... keep their parent", lambda v: s(v, "held", "whole_eye", "same_parent"))
    row("... flow equal to the last bit", lambda v: pct(s(v, "held", "whole_eye", "flow_bit"), s(v, "held", "whole_eye", "channels")))
    row("... no longer 0.485 mm2", lambda v: s(v, "held", "whole_eye", "lost_photo"))
    row("new channels of 0.485 mm2, whole eye", lambda v: s(v, "held", "whole_eye", "new_photo"))
    row("largest relative change of a held flow", lambda v: f"{max(data[x][v]['held']['held_largest_relative_change'] for x in seeds):.3g}")
    row("thin sites within 2.4 mm", lambda v: s(v, "held", "within_2.4", "thin_sites"))
    row("... on another held channel than in the unchanged eye", lambda v: pct(s(v, "held", "within_2.4", "thin_on_another_held"), s(v, "held", "within_2.4", "thin_sites")))
    row("... with another parent", lambda v: pct(s(v, "held", "within_2.4", "thin_other_parent"), s(v, "held", "within_2.4", "thin_sites")))
    row("sites of the whole eye whose held channel is another", lambda v: s(v, "held", "whole_eye", "label_changed_sites"))
    row("sites beyond 2.4 mm with another parent", lambda v: s(v, "held", "whole_eye", "other_parent_beyond_reach"))
    row("rows of the held channels within 2.4 mm (node table)", lambda v: s(v, "held_rows", "rows"))
    row("... gone", lambda v: pct(s(v, "held_rows", "gone"), s(v, "held_rows", "rows")))
    row("... lumen more than 1 % off", lambda v: pct(s(v, "held_rows", "lumen_off_1pct"), s(v, "held_rows", "rows")))
    row("... lumen more than 10 % off", lambda v: pct(s(v, "held_rows", "lumen_off_10pct"), s(v, "held_rows", "rows")))
    row("... largest change of lumen", lambda v: f"{100 * max(data[x][v]['held_rows']['largest_lumen_change'] for x in seeds):.0f} %")
    row("... more than 10 um from where they lay", lambda v: pct(s(v, "held_rows", "moved_over_10um"), s(v, "held_rows", "rows")))
    row("... more than 50 um", lambda v: s(v, "held_rows", "moved_over_50um"))
    row("... more than 100 um", lambda v: s(v, "held_rows", "moved_over_100um"))
    row("... largest move (um)", lambda v: f"{max(data[x][v]['held_rows']['largest_move']['um'] for x in seeds):.0f}")
    row("... largest move of a row of 30 um and more (um)", lambda v: f"{max(data[x][v]['held_rows']['largest_move_of_a_row_of_30um_um'] for x in seeds):.0f}")
    row("... flow in the TABLE was 0.485 mm2 or more and is less", lambda v: s(v, "held_rows", "table_flow_fell_below_photo"))
    row("wide rows near the fovea (30 um and more, within 1.5 mm)", lambda v: s(v, "held_rows", "wide_rows_within_1_5", "rows"))
    row("... lumen more than 1 % off", lambda v: pct(s(v, "held_rows", "wide_rows_within_1_5", "off_1pct"), s(v, "held_rows", "wide_rows_within_1_5", "rows")))
    row("... largest change of lumen", lambda v: f"{100 * max(data[x][v]['held_rows']['wide_rows_within_1_5']['largest_change'] for x in seeds):.1f} %")
    row("... were under 40 um and are 40 um or more", lambda v: s(v, "held_rows", "wide_rows_within_1_5", "crossed_40_up"))
    row("... were 40 um or more and are under 40 um", lambda v: s(v, "held_rows", "wide_rows_within_1_5", "crossed_40_down"))
    lines.append("")
u = [data[x]["U"] for x in FRESH + JUDGE]
lines.append(f"Unchanged eyes (16): sites within 2.4 mm {sum(r['demand']['sites_within_2_4'] for r in u)}, every one with the demand "
             f"{u[0]['demand']['demand_min']:.9f} mm2 (distinct values within 2.4 mm: {max(r['demand']['demand_distinct'] for r in u)}); rows of sites "
             f"{sum(r['invariants']['site_rows'] for r in u)}, of them with another flow in the table than their site has in the state "
             f"{sum(r['invariants']['site_rows_with_other_flow_than_state'] for r in u)} (by more than 1e-9: {sum(r['invariants']['site_rows_with_flow_off_by_1e9_from_state'] for r in u)}).")
(HERE / "tables" / "totals.md").write_text("\n".join(lines) + "\n")
starts = sorted(blocks.values()) + [len(lines) - 1]
for (label, start), name in zip(sorted(blocks.items(), key=lambda kv: kv[1]), ("fresh", "judge10", "all16")):
    end = starts[starts.index(start) + 1]
    (HERE / "tables" / f"totals_{name}.md").write_text("\n".join(lines[start:end]).rstrip() + "\n")
print("\n".join(lines))
