"""Tables of the check: every quantity per eye and variant, the worst eye, the counts beyond the stated
limits; and my numbers against the colleague's for the judging eyes that both of us measured.

    vtables.py   -> tables/*.md, work/compare.json
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
BUILD = HERE.parent / "build"
FRESH = [3001, 3002, 3003, 3004, 3005, 3006]
JUDGE = [0, 7, 2001, 2004, 2006, 2009, 2011, 103, 104, 108]
VARIANTS = ["U", "S", "S0", "Bm", "B0", "Bs"]
NAME = {"U": "U", "S": "S", "S0": "S0", "Bm": "B-", "B0": "B0", "Bs": "B*"}


def load(seeds):
    return {s: json.loads((HERE / "work" / "measure" / f"{s}.json").read_text()) for s in seeds
            if (HERE / "work" / "measure" / f"{s}.json").exists()}


def get(rec, path):
    for key in path.split("/"):
        if rec is None or key not in rec:
            return None
        rec = rec[key]
    return rec


def fmt(v, digits):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, int):
        return str(v)
    return f"{v:.{digits}f}"


def table(title, data, seeds, path, digits=2, worst=None, limits=(), scale=1.0, variants=VARIANTS, derive=None):
    """One quantity per eye and variant. `worst`: "min" or "max"; `limits`: (text, test(value, value of U))."""
    lines = [f"**{title}**", "", "| eye | " + " | ".join(NAME[v] for v in variants) + " |", "|---|" + "---|" * len(variants)]
    cols = {v: [] for v in variants}
    for s in seeds:
        row = []
        for v in variants:
            rec = data[s].get(v)
            val = derive(rec, data[s]["U"]) if derive else get(rec, path)
            if isinstance(val, (int, float)) and not isinstance(val, bool) and scale != 1.0:
                val = val * scale
            cols[v].append(val)
            row.append(fmt(val, digits))
        lines.append(f"| {s} | " + " | ".join(row) + " |")
    nums = {v: [x for x in cols[v] if isinstance(x, (int, float)) and not isinstance(x, bool) and x == x] for v in variants}
    if all(nums[v] for v in variants if any(c is not None for c in cols[v])):
        lines.append("| mean | " + " | ".join(fmt(sum(nums[v]) / len(nums[v]), digits) if nums[v] else "" for v in variants) + " |")
    if worst:
        pick = min if worst == "min" else max
        cells = []
        for v in variants:
            if not nums[v]:
                cells.append("")
                continue
            w = pick(nums[v])
            eye = seeds[[x for x in cols[v]].index(w)]
            cells.append(f"{fmt(w, digits)} ({eye})")
        lines.append(f"| worst eye ({'least' if worst == 'min' else 'greatest'}) | " + " | ".join(cells) + " |")
    for text, test in limits:
        cells = []
        for v in variants:
            n = sum(1 for x, u in zip(cols[v], cols["U"] if "U" in cols else cols[v]) if x is not None and test(x, u))
            cells.append(f"{n} of {sum(x is not None for x in cols[v])}" if any(x is not None for x in cols[v]) else "")
        lines.append(f"| {text} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def share(num, den):
    def f(rec, _u):
        a, b = get(rec, num), get(rec, den)
        return None if a is None or not b else 100.0 * a / b
    return f


def all_tables(data, seeds, label):
    target40, tol40 = 0.22946884002150664, 0.042493752222940724
    out = [f"# {label}: every table, per eye\n"]
    t = lambda *a, **k: out.append(table(*a, **k))  # noqa: E731
    t("Invariants: every one holds (state and node table)", data, seeds, "invariants/holds")
    t("Proper crossings of rows of one type (arteries + veins), my checker", data, seeds, None, 0, "max",
      derive=lambda r, u: r["invariants"]["crossings_of_own_type_1"] + r["invariants"]["crossings_of_own_type_2"])
    t("Rows wider than their parent row", data, seeds, "invariants/rows_wider_than_parent", 0, "max")
    t("Flow against my own sum of the demand that hangs on a channel: largest relative error (units of 1e-15)", data, seeds,
      "invariants/flow_largest_relative_error", 2, "max", scale=1e15)
    t("Venous vessels in the plexus edge of an arterial vessel (0.485 mm2 and more), my count", data, seeds, "invariants/shared_edges_mine", 0, "max")
    t("The engine's shared_edges_left", data, seeds, "invariants/shared_edges_left_engine", 0, "max")
    t("Rows of sites whose flow in the table is not the flow of their site in the state", data, seeds, "invariants/site_rows_with_other_flow_than_state", 0)
    t("Plexus edges within 2.4 mm that hold a drawn channel (0.07 mm2 and more) of both systems", data, seeds, "invariants/drawn_edges_with_both_systems_within_2.4", 0, "max")
    t("Nearest row of 40 um and more to the fovea (mm)", data, seeds, "tail/nearest_ge40_mm", 3, "min",
      [("eyes with such a row within 0.6 mm", lambda v, u: v < 0.6), ("eyes with such a row within 0.85 mm", lambda v, u: v < 0.85),
       ("eyes where it lies more than 0.01 mm from U's", lambda v, u: abs(v - u) > 0.01)])
    t("Nearest row of 60 um and more to the fovea (mm)", data, seeds, "tail/nearest_ge60_mm", 3, "min",
      [("eyes with such a row within 0.6 mm", lambda v, u: v < 0.6), ("eyes with such a row within 0.85 mm", lambda v, u: v < 0.85)])
    t("Widest row with a point within 0.8 mm of the fovea (um)", data, seeds, "tail/widest_within_0.8_um", 1, "max",
      [("eyes with a row of 40 um and more within 0.8 mm", lambda v, u: v >= 40.0), ("eyes in which it is more than 10 % wider than in U", lambda v, u: v > 1.1 * u)])
    t("The package's card: fovea to the nearest vessel whose label is wider than 40 um, tolerances from the target", data, seeds,
      "card/fovea_to_vessel_gt40um_dfd_tolerances", 2, "min",
      [("eyes more than two tolerances too near", lambda v, u: v < -2.0), ("eyes more than one tolerance too near", lambda v, u: v < -1.0)])
    t("The same for labels wider than 60 um", data, seeds, "card/fovea_to_vessel_gt60um_dfd_tolerances", 2, "min",
      [("eyes more than two tolerances too near", lambda v, u: v < -2.0)])
    vs = [v for v in VARIANTS if v != "U"]
    t("Held channels within 2.4 mm: how many (0.485 mm2 and more in the unchanged eye, both systems)", data, seeds, "held/within_2.4/channels", 0, variants=vs)
    t("Held channels within 2.4 mm: keep their parent", data, seeds, "held/within_2.4/same_parent", 0, variants=vs)
    t("Held channels within 2.4 mm: flow within 1 % (per cent of the channels)", data, seeds, None, 1, "min", variants=vs, derive=share("held/within_2.4/within_1pct", "held/within_2.4/channels"))
    t("Held channels within 2.4 mm: flow within 10 % (per cent)", data, seeds, None, 1, "min", variants=vs, derive=share("held/within_2.4/within_10pct", "held/within_2.4/channels"))
    t("Held channels within 2.4 mm: fallen below 0.485 mm2 (per cent)", data, seeds, None, 1, "max", variants=vs, derive=share("held/within_2.4/below_photo", "held/within_2.4/channels"))
    t("Held channels within 2.4 mm: fallen below 0.07 mm2, no row (per cent)", data, seeds, None, 1, "max", variants=vs, derive=share("held/within_2.4/below_row", "held/within_2.4/channels"))
    t("Channels within 2.4 mm that are photograph-wide and were not", data, seeds, "held/within_2.4/new_photo", 0, "max", variants=vs)
    t("Held channels, whole eye: how many", data, seeds, "held/whole_eye/channels", 0, variants=vs)
    t("Held channels, whole eye: keep their parent", data, seeds, "held/whole_eye/same_parent", 0, variants=vs)
    t("Held channels, whole eye: lost (no longer 0.485 mm2)", data, seeds, "held/whole_eye/lost_photo", 0, "max", variants=vs)
    t("Held channels, whole eye: new channels of 0.485 mm2 and more", data, seeds, "held/whole_eye/new_photo", 0, "max", variants=vs)
    t("Largest relative change of the flow of a held channel, whole eye", data, seeds, "held/held_largest_relative_change", 4, "max", variants=vs)
    t("Thin sites within 2.4 mm: how many", data, seeds, "held/within_2.4/thin_sites", 0, variants=vs)
    t("Thin sites within 2.4 mm: hang on another held channel than in the unchanged eye", data, seeds, "held/within_2.4/thin_on_another_held", 0, "max", variants=vs)
    t("Sites of the whole eye whose held channel is another", data, seeds, "held/whole_eye/label_changed_sites", 0, "max", variants=vs)
    t("Sites beyond 2.4 mm with another parent", data, seeds, "held/whole_eye/other_parent_beyond_reach", 0, "max", variants=vs)
    t("Rows of the held channels: how many (node table, site within 2.4 mm)", data, seeds, "held_rows/rows", 0, variants=vs)
    t("Rows of the held channels: gone from the table", data, seeds, "held_rows/gone", 0, "max", variants=vs)
    t("Rows of the held channels: lumen more than 1 % off (per cent of the rows)", data, seeds, None, 1, "max", variants=vs, derive=share("held_rows/lumen_off_1pct", "held_rows/rows"))
    t("Rows of the held channels: lumen more than 10 % off (per cent)", data, seeds, None, 1, "max", variants=vs, derive=share("held_rows/lumen_off_10pct", "held_rows/rows"))
    t("Rows of the held channels: largest change of lumen (per cent)", data, seeds, "held_rows/largest_lumen_change", 1, "max", variants=vs, scale=100.0)
    t("Rows of the held channels: more than 10 um from where they lay (per cent of the rows)", data, seeds, None, 1, "max", variants=vs, derive=share("held_rows/moved_over_10um", "held_rows/rows"))
    t("Rows of the held channels: more than 50 um from where they lay", data, seeds, "held_rows/moved_over_50um", 0, "max", variants=vs)
    t("Rows of the held channels: more than 100 um from where they lay", data, seeds, "held_rows/moved_over_100um", 0, "max", variants=vs)
    t("Rows of the held channels: largest move (um)", data, seeds, "held_rows/largest_move/um", 0, "max", variants=vs)
    t("Rows of the held channels: lumen of the row that moves most (um)", data, seeds, "held_rows/largest_move/lumen_um", 1, variants=vs)
    t("Rows of the held channels: largest move of a row of 30 um and more (um)", data, seeds, "held_rows/largest_move_of_a_row_of_30um_um", 1, "max", variants=vs)
    t("Rows of the held channels: flow IN THE TABLE was 0.485 mm2 or more and is less now", data, seeds, "held_rows/table_flow_fell_below_photo", 0, "max", variants=vs)
    t("Length of rows within 2.4 mm whose flow in the table is 0.485 mm2 or more (mm): variant over unchanged, per cent", data, seeds, None, 1, "min", variants=vs,
      derive=share("held_rows/photo_wide_row_mm_variant", "held_rows/photo_wide_row_mm_unchanged"))
    t("Wide rows near the fovea: how many (30 um and more in the unchanged table, site within 1.5 mm)", data, seeds, "held_rows/wide_rows_within_1_5/rows", 0, variants=vs)
    t("Wide rows near the fovea: lumen more than 1 % off", data, seeds, "held_rows/wide_rows_within_1_5/off_1pct", 0, "max", variants=vs)
    t("Wide rows near the fovea: largest change of lumen (per cent)", data, seeds, "held_rows/wide_rows_within_1_5/largest_change", 2, "max", variants=vs, scale=100.0)
    t("Wide rows near the fovea: were under 40 um and are 40 um or more", data, seeds, "held_rows/wide_rows_within_1_5/crossed_40_up", 0, "max", variants=vs)
    t("Wide rows near the fovea: were 40 um or more and are under 40 um", data, seeds, "held_rows/wide_rows_within_1_5/crossed_40_down", 0, "max", variants=vs)
    t("Wide rows near the fovea: gone from the table", data, seeds, "held_rows/wide_rows_within_1_5/gone", 0, "max", variants=vs)
    t("Thin rows (under 15 um, 0.8 to 1.5 mm): share of their length within 30 degrees of the radius", data, seeds, "thin_directions/within_30", 2)
    t("Thin rows (under 15 um, 0.8 to 1.5 mm): share of their length more than 60 degrees off the radius", data, seeds, "thin_directions/beyond_60", 2, "max", [("eyes above 0.50", lambda v, u: v > 0.5)])
    t("Drawn length per area, 0.8 to 1.5 mm (mm/mm2)", data, seeds, "density/mm_per_mm2_0.8_to_1.5", 2, "min",
      [("eyes more than 10 % below the unchanged eye", lambda v, u: v < 0.9 * u)])
    t("Drawn length per area, 1.5 to 2 mm (mm/mm2)", data, seeds, "density/mm_per_mm2_1.5_to_2.0", 2, "min",
      [("eyes more than 10 % below the unchanged eye", lambda v, u: v < 0.9 * u)])
    t("Tissue farther than 150 um from the axis of any drawn vessel, 0.8 to 1.5 mm (per cent)", data, seeds, "density/bare_150um_0.8_to_1.5", 2, "max",
      [("eyes above 3 %", lambda v, u: v > 3.0)], scale=100.0)
    t("Tissue farther than 150 um from the axis of any drawn vessel, 1.5 to 2 mm (per cent)", data, seeds, "density/bare_150um_1.5_to_2.0", 2, "max", [("eyes above 3 %", lambda v, u: v > 3.0)], scale=100.0)
    t("Vessels of 20 um and more into the 3 mm field (across the 1.5 mm circle inwards)", data, seeds, "built_for/supplying", 0, None,
      [("eyes within 14 to 18", lambda v, u: 14 <= v <= 18), ("eyes with fewer than in U", lambda v, u: v < u)])
    t("Side branches per mm of a supplying vessel", data, seeds, "built_for/side_branches_per_mm", 2, None, [("eyes with more than in U", lambda v, u: v > u)])
    for r in ("0.8", "1.0", "1.2"):
        t(f"Rows across the {r} mm circle", data, seeds, f"built_for/rows_on_{r}", 0, None, [("eyes with fewer than in U", lambda v, u: v < u)])
    t("Rows of 15 um and more across the 1.2 mm circle", data, seeds, "built_for/rows_on_1.2_ge15", 0)
    t("Straight rows aimed at the fovea on the 1.2 mm circle", data, seeds, "built_for/straight_radial_on_1.2", 0, None, [("eyes with fewer than in U", lambda v, u: v < u)])
    t("Moves of the stage, all rounds (both systems)", data, seeds, None, 0, variants=vs,
      derive=lambda r, u: None if not r["stage"]["moved"] else sum(sum(x) for x in r["stage"]["moved"].values()))
    t("Moves taken back by the bound, all rounds", data, seeds, None, 0, variants=vs,
      derive=lambda r, u: None if not r["stage"]["taken_back"] else sum(sum(x) for x in r["stage"]["taken_back"].values()))
    t("Last round with a move (of 40)", data, seeds, None, 0, "max", variants=vs,
      derive=lambda r, u: None if not r["stage"]["moved"] else max([i + 1 for i, (a, b) in enumerate(zip(*r["stage"]["moved"].values())) if a + b > 0], default=0))
    return "\n".join(out)


# my quantity -> the colleague's (results_judge.json), with the tolerance below which the two are "the same"
PAIRS = [
    ("tail/nearest_ge40_mm", "tail/nearest_ge40_mm", 1e-9),
    ("tail/nearest_ge60_mm", "tail/nearest_ge60_mm", 1e-9),
    ("tail/widest_within_0.8_um", "tail/widest_within_0.8_um", 1e-9),
    ("card/fovea_to_vessel_gt40um_dfd", "card/fovea_to_vessel_gt40um_dfd", 1e-12),
    ("card/fovea_to_vessel_gt40um_dfd_tolerances", "card/fovea_to_vessel_gt40um_dfd_tolerances_from_target", 1e-9),
    ("card/fovea_to_vessel_gt60um_dfd", "card/fovea_to_vessel_gt60um_dfd", 1e-12),
    ("held/within_2.4/channels", "held/within_2.4/channels", 0),
    ("held/within_2.4/same_parent", "held/within_2.4/same_parent", 0),
    ("held/within_2.4/within_1pct", "held/within_2.4/flow_within_1pct", 0),
    ("held/within_2.4/within_10pct", "held/within_2.4/flow_within_10pct", 0),
    ("held/within_2.4/below_photo", "held/within_2.4/below_photo", 0),
    ("held/within_2.4/below_row", "held/within_2.4/below_row", 0),
    ("held/within_2.4/new_photo", "held/within_2.4/new_photo", 0),
    ("held/whole_eye/channels", "held/whole_eye/channels", 0),
    ("held/whole_eye/same_parent", "held/whole_eye/same_parent", 0),
    ("held/whole_eye/flow_bit", "held/whole_eye/flow_to_the_bit", 0),
    ("held/whole_eye/new_photo", "held/whole_eye/new_photo", 0),
    ("held/held_largest_relative_change", "held/held_flow_largest_relative_change_whole_eye", 1e-12),
    ("thin_directions/within_30", "thin_directions/within_30_deg_of_the_radius_0.8_to_1.5", 0.005),
    ("thin_directions/beyond_60", "thin_directions/more_than_60_deg_off_the_radius_0.8_to_1.5", 0.005),
    ("density/mm_per_mm2_0.8_to_1.5", "density/mm_per_mm2_0.8_to_1.5", 0.05),
    ("density/mm_per_mm2_1.5_to_2.0", "density/mm_per_mm2_1.5_to_2", 0.05),
    ("density/bare_150um_0.8_to_1.5", "density/tissue_farther_than_150um_0.8_to_1.5", 0.003),
    ("density/bare_150um_1.5_to_2.0", "density/tissue_farther_than_150um_1.5_to_2", 0.003),
    ("built_for/supplying", "built_for/supplying", 0),
    ("built_for/side_branches_per_mm", "built_for/side_branches_per_mm", 1e-9),
    ("built_for/rows_on_0.8", "built_for/rows_on_0.8", 0),
    ("built_for/rows_on_1.0", "built_for/rows_on_1.0", 0),
    ("built_for/rows_on_1.2", "built_for/rows_on_1.2", 0),
    ("built_for/rows_on_1.2_ge15", "built_for/rows_on_1.2_ge15", 0),
    ("built_for/straight_radial_on_1.2", "built_for/straight_radial_on_1.2", 0),
    ("invariants/rows_wider_than_parent", "invariants/rows_wider_than_parent", 0),
    ("invariants/site_rows_with_other_flow_than_state", "invariants/site_rows_with_other_flow_than_the_state", 0),
    ("invariants/shared_edges_mine", "invariants/shared_edges_my_count", 0),
    ("nodes", "nodes", 0),
]


def compare(data):
    theirs = json.loads((BUILD / "results_judge.json").read_text())
    lines = ["| quantity (mine) | eye-variants compared | the same | largest difference | where | mine | the colleague's |", "|---|---|---|---|---|---|---|"]
    record = {}
    for mine, their, tol in PAIRS:
        n = same = 0
        worst = (0.0, None, None, None)
        for s in JUDGE:
            if s not in data:
                continue
            for v in VARIANTS:
                a = get(data[s].get(v), mine)
                b = get(theirs[str(s)].get(v), their)
                if a is None or b is None:
                    continue
                n += 1
                d = abs(float(a) - float(b))
                same += d <= tol
                if d > worst[0]:
                    worst = (d, f"{s} {NAME[v]}", a, b)
        record[mine] = dict(compared=n, same=same, largest=worst[0], where=worst[1], mine=worst[2], theirs=worst[3], tolerance=tol)
        lines.append(f"| {mine} | {n} | {same} | {worst[0]:.3g} | {worst[1] or ''} | {'' if worst[2] is None else f'{worst[2]:.6g}'} | {'' if worst[3] is None else f'{worst[3]:.6g}'} |")
    (HERE / "work" / "compare.json").write_text(json.dumps(record, indent=1))
    return "\n".join(lines) + "\n"


def main():
    (HERE / "tables").mkdir(exist_ok=True)
    fresh, judge = load(FRESH), load(JUDGE)
    if fresh:
        (HERE / "tables" / "fresh_all.md").write_text(all_tables(fresh, [s for s in FRESH if s in fresh], "The six eyes nobody had used (3001 to 3006)"))
    if judge:
        (HERE / "tables" / "judge10_all.md").write_text(all_tables(judge, [s for s in JUDGE if s in judge], "Ten of the twenty-two judging eyes"))
        text = compare(judge)
        (HERE / "tables" / "mine_against_theirs.md").write_text(text)
        print(text)
    both = {**fresh, **judge}
    if both:
        (HERE / "tables" / "all16.md").write_text(all_tables(both, [s for s in FRESH + JUDGE if s in both], "All sixteen eyes of the check"))
    print("tables written:", len(fresh), "fresh,", len(judge), "judging eyes")


if __name__ == "__main__":
    main()
