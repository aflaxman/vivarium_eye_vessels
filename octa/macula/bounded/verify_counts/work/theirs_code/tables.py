"""The tables of the answer: per eye, with the mean, the worst eye and the count of eyes beyond each limit.

    py.sh code/tables.py dev|judge VARIANT [VARIANT ...]
        -> tables/SET_ID.md (one file per table), tables/SET_all.md, results_SET.json (every number of every eye)

Nothing is added up across quantities. "Worst" is the eye in which the quantity is least or greatest,
whichever is the fault. A limit is stated in the row that counts the eyes beyond it.
"""
from __future__ import annotations

import json
import sys
from typing import Any, Callable

import numpy as np

from common import DEV, HERE, JUDGE, LABEL, WORK

Getter = Callable[[dict, dict], Any]


def load(seed: int, name: str) -> dict | None:
    path = WORK / "measure" / f"{seed}__{name}.json"
    return json.loads(path.read_text()) if path.exists() else None


def cell(value: Any, fmt: str) -> str:
    if value is None:
        return "none"
    if isinstance(value, bool):
        return "yes" if value else "no"
    return fmt.format(value)


def head(name: str) -> str:
    return LABEL.get(name, name).split(" ")[0]


def per_eye(
    title: str,
    seeds: list[int],
    names: list[str],
    data: dict,
    get: Getter,
    fmt: str = "{:.2f}",
    worst: str | None = None,
    limits: list[tuple[str, Callable[[Any, Any], bool]]] | None = None,
    note: str = "",
    absent: float | None = None,
) -> str:
    """A table with one row per eye and one column per variant. `get(m, u)` takes the result of the eye under
    the variant and under U. `worst`: "min" or "max". `limits`: (text, test(value, value under U)).
    `absent`: what a missing value (no such row in the eye) counts as in mean and worst (None: left out)."""
    lines = [f"**{title}**", ""]
    if note:
        lines += [note, ""]
    lines += ["| eye | " + " | ".join(head(n) for n in names) + " |", "|---|" + "---|" * len(names)]
    values: dict[str, list] = {n: [] for n in names}
    for seed in seeds:
        row = []
        for n in names:
            m, u = data[seed].get(n), data[seed].get("U")
            v = get(m, u) if m is not None else None
            values[n].append(v)
            row.append(cell(v, fmt) if m is not None else "")
        lines.append(f"| {seed} | " + " | ".join(row) + " |")

    def numbers(n: str) -> np.ndarray:
        return np.array([absent if v is None else v for v in values[n] if v is not None or absent is not None], float)

    if not isinstance(next((v for v in values[names[0]] if v is not None), 0.0), bool):
        lines.append("| **mean** | " + " | ".join(cell(float(numbers(n).mean()), fmt) if len(numbers(n)) else "" for n in names) + " |")
        lines.append("| SD between eyes | " + " | ".join(cell(float(numbers(n).std(ddof=1)), fmt) if len(numbers(n)) > 1 else "" for n in names) + " |")
        if worst:
            cells = []
            for n in names:
                pairs = [(v, s) for v, s in zip(values[n], seeds) if v is not None]
                if not pairs:
                    cells.append("")
                    continue
                v, s = (min if worst == "min" else max)(pairs)
                cells.append(f"{cell(v, fmt)} (eye {s})")
            lines.append(f"| **worst eye** ({'least' if worst == 'min' else 'greatest'}) | " + " | ".join(cells) + " |")
    for text, test in limits or []:
        cells = []
        for n in names:
            count = sum(
                bool(test(v, get(data[s].get("U"), data[s].get("U")))) for v, s in zip(values[n], seeds) if data[s].get(n) is not None
            )
            total = sum(data[s].get(n) is not None for s in seeds)
            cells.append(f"{count} of {total}")
        lines.append(f"| **{text}** | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def held_table(seeds: list[int], name: str, data: dict) -> str:
    keys = ("channels", "same_parent", "flow_within_1pct", "flow_within_10pct", "below_photo", "below_row", "new_photo")
    lines = [
        f"**Held vessels under {LABEL.get(name, name)}**: the channels of 0.485 mm2 and more of the unchanged eye within 2.4 mm of the fovea, both systems, one by one in the variant",
        "",
        "| eye | such channels in U | keep their parent | flow within 1 % | flow within 10 % | fall below 0.485 mm2 | fall below 0.07 mm2 (no row any more) | channels that become 0.485 mm2 and were not |",
        "|---|---|---|---|---|---|---|---|",
    ]
    total = dict.fromkeys(keys, 0)
    worst = (0.0, None)
    for seed in seeds:
        m = data[seed].get(name)
        if m is None:
            continue
        h = m["held"]["within_2.4"]
        for k in keys:
            total[k] += h[k]
        share = h["below_row"] / max(h["channels"], 1)
        if worst[1] is None or share > worst[0]:
            worst = (share, seed)
        c = h["channels"]
        lines.append(
            f"| {seed} | {c} | {h['same_parent']} | {h['flow_within_1pct']} ({100 * h['flow_within_1pct'] / c:.0f} %) | {h['flow_within_10pct']} ({100 * h['flow_within_10pct'] / c:.0f} %) | "
            f"{h['below_photo']} ({100 * h['below_photo'] / c:.1f} %) | {h['below_row']} ({100 * h['below_row'] / c:.1f} %) | {h['new_photo']} |"
        )
    c = max(total["channels"], 1)
    lines.append(
        f"| **all eyes** | {total['channels']} | {total['same_parent']} ({100 * total['same_parent'] / c:.2f} %) | {total['flow_within_1pct']} ({100 * total['flow_within_1pct'] / c:.1f} %) | "
        f"{total['flow_within_10pct']} ({100 * total['flow_within_10pct'] / c:.1f} %) | {total['below_photo']} ({100 * total['below_photo'] / c:.1f} %) | "
        f"{total['below_row']} ({100 * total['below_row'] / c:.1f} %) | {total['new_photo']} |"
    )
    lines.append(f"| **worst eye** (largest share without a row) | | | | | | {100 * worst[0]:.1f} % (eye {worst[1]}) | |")
    return "\n".join(lines) + "\n"


def moves_table(seeds: list[int], name: str, data: dict) -> str:
    lines = [
        f"**Rows of the node table beyond the reach under {LABEL.get(name, name)}**: rows of tissue sites that both tables have, against the unchanged eye",
        "",
        "| eye | 2.4 to 4 mm: rows | moved over 1 um | over 10 um | largest move (um) | lumen off by over 1 % | largest lumen change | rows only in U / only in the variant | beyond 4 mm: rows | moved over 1 um | over 10 um | largest move (um) | lumen off by over 1 % | largest lumen change | rows only in U / only in the variant | farthest row that moves over 1 um / over 10 um (mm from the fovea) |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    worst_near = worst_far = far_1 = far_10 = 0.0
    eyes_far_10 = eyes_far_1 = eyes_near_10 = 0

    def far(value: float | None) -> str:
        return "none" if value is None else f"{value:.2f}"

    count = 0
    for seed in seeds:
        m = data[seed].get(name)
        if m is None:
            continue
        count += 1
        t = m["table_moves"]
        a, b = t["2.4_to_4"], t["beyond_4"]
        worst_near, worst_far = max(worst_near, a["largest_move_um"]), max(worst_far, b["largest_move_um"])
        eyes_far_10 += b["moved_over_10um"] > 0
        eyes_far_1 += b["moved_over_1um"] > 0
        eyes_near_10 += a["moved_over_10um"] > 0
        lines.append(
            f"| {seed} | {a['site_rows']} | {a['moved_over_1um']} | {a['moved_over_10um']} | {a['largest_move_um']:.1f} | {a['lumen_off_over_1pct']} | {100 * a['largest_lumen_change']:.1f} % | "
            f"{a['rows_only_unchanged']} / {a['rows_only_variant']} | {b['site_rows']} | {b['moved_over_1um']} | {b['moved_over_10um']} | {b['largest_move_um']:.1f} | {b['lumen_off_over_1pct']} | "
            f"{100 * b['largest_lumen_change']:.2f} % | {b['rows_only_unchanged']} / {b['rows_only_variant']} | {far(t['farthest_site_row_that_moves_over_1um_mm'])} / {far(t['farthest_site_row_that_moves_over_10um_mm'])} |"
        )
        far_1 = max(far_1, t["farthest_site_row_that_moves_over_1um_mm"] or 0.0)
        far_10 = max(far_10, t["farthest_site_row_that_moves_over_10um_mm"] or 0.0)
    lines.append(
        f"| **all eyes** | | | eyes with a row that moves over 10 um: {eyes_near_10} of {count} | worst {worst_near:.1f} | | | | | eyes with a row that moves over 1 um: {eyes_far_1} of {count} | "
        f"over 10 um: {eyes_far_10} of {count} | worst {worst_far:.1f} | | | | farthest {far_1:.2f} / {far_10:.2f} |"
    )
    return "\n".join(lines) + "\n"


def invariants_table(seeds: list[int], names: list[str], data: dict) -> str:
    rows = [
        ("each system one tree with one root (state and node table)", lambda i: i["one_tree_one_root"]),
        ("the flow of a channel is the demand that hangs on it (largest relative error under 1e-9)", lambda i: i["flow_is_the_hanging_demand_max_rel_error"] < 1e-9),
        ("no vessel crosses a vessel of its own type (0 proper crossings)", lambda i: i["crossings_of_own_type"] == 0),
        ("no row wider than its parent", lambda i: i["rows_wider_than_parent"] == 0),
        ("the radius a function of flow and type alone, rising with the flow", lambda i: i["radius_a_function_of_flow_and_type"]),
        ("venous vessels in the edge of an arterial vessel: my count equals the engine's `shared_edges_left`", lambda i: i["shared_edges_my_count"] == i["shared_edges_left_engine"]),
    ]  # fmt: skip
    lines = [
        "**The invariants of the package**: eyes in which each holds, of the eyes grown",
        "",
        "| invariant | " + " | ".join(head(n) for n in names) + " |",
        "|---|" + "---|" * len(names),
    ]
    for text, test in rows:
        cells = []
        for n in names:
            ms = [data[s][n] for s in seeds if data[s].get(n) is not None]
            cells.append(f"{sum(bool(test(m['invariants'])) for m in ms)} of {len(ms)}")
        lines.append(f"| {text} | " + " | ".join(cells) + " |")
    cells = []
    for n in names:
        ms = [(s, data[s][n]) for s in seeds if data[s].get(n) is not None]
        left = [(s, m["invariants"]["shared_edges_left_engine"]) for s, m in ms if m["invariants"]["shared_edges_left_engine"]]
        cells.append("none" if not left else ", ".join(f"eye {s}: {k}" for s, k in left))
    lines.append("| eyes with a venous vessel left in the edge of an arterial one (`shared_edges_left`) | " + " | ".join(cells) + " |")
    cells = []
    for n in names:
        ms = [data[s][n] for s in seeds if data[s].get(n) is not None]
        cells.append(f"{max(m['invariants']['flow_is_the_hanging_demand_max_rel_error'] for m in ms):.1e}")
    lines.append("| largest relative error of a flow against my own sum from the leaves | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def stage_table(seeds: list[int], names: list[str], data: dict) -> str:
    lines = [
        "**The rounds of the stage** (channels of both systems that have another parent at the end of a round than at its beginning)",
        "",
        "| | " + " | ".join(head(n) for n in names if n != "U") + " |",
        "|---|" + "---|" * (len(names) - 1),
    ]

    def stat(key: str, how: Callable) -> list[str]:
        cells = []
        for n in names:
            if n == "U":
                continue
            v = [data[s][n]["stage"].get(key) for s in seeds if data[s].get(n) is not None]
            v = [x for x in v if x is not None]
            cells.append(how(v) if v else "")
        return cells

    lines.append("| moved in the first round: mean (least to most) | " + " | ".join(stat("moved_first_round", lambda v: f"{np.mean(v):.0f} ({min(v)} to {max(v)})")) + " |")
    lines.append("| moved in all rounds: mean | " + " | ".join(stat("moved_all_rounds", lambda v: f"{np.mean(v):.0f}")) + " |")
    lines.append("| last round with a move: median (least to most) | " + " | ".join(stat("last_round_with_a_move", lambda v: f"{np.median(v):.0f} ({min(v)} to {max(v)})")) + " |")
    lines.append("| eyes in which a channel still moves in the last round | " + " | ".join(stat("moved_per_round", lambda v: f"{sum(x[-1] > 0 for x in v)} of {len(v)}")) + " |")
    lines.append("| moved in the last five rounds: mean per eye | " + " | ".join(stat("moved_per_round", lambda v: f"{np.mean([sum(x[-5:]) for x in v]):.1f}")) + " |")
    lines.append("| moves taken back by the bound, all rounds: mean per eye | " + " | ".join(stat("taken_back_all_rounds", lambda v: f"{np.mean(v):.0f}")) + " |")
    lines.append("| processor seconds of the closing of development: mean | " + " | ".join(stat("seconds_closing", lambda v: f"{np.mean(v):.2f}")) + " |")
    return "\n".join(lines) + "\n"


def relative_below(share: float) -> Callable[[Any, Any], bool]:
    return lambda v, u: v is not None and u is not None and v < (1.0 - share) * u


def build(which: str, names: list[str]) -> dict[str, str]:
    seeds = DEV if which == "dev" else JUDGE
    data = {s: {n: load(s, n) for n in names} for s in seeds}
    seeds = [s for s in seeds if data[s].get("U") is not None]
    T: dict[str, str] = {}
    T["a_invariants"] = invariants_table(seeds, names, data)
    T["a_stage"] = stage_table(seeds, names, data)
    # b: the tail
    T["b1_nearest_40"] = per_eye(
        "Nearest row of 40 um and more: distance from the fovea (mm)", seeds, names, data,
        lambda m, u: m["tail"]["nearest_ge40_mm"], worst="min", absent=None,
        limits=[("eyes with such a row within 0.6 mm", lambda v, u: v is not None and v < 0.6),
                ("eyes with such a row within 0.85 mm", lambda v, u: v is not None and v < 0.85),
                ("eyes in which it lies more than 0.05 mm nearer than in U", lambda v, u: v is not None and u is not None and v < u - 0.05)],
    )  # fmt: skip
    T["b2_nearest_60"] = per_eye(
        "Nearest row of 60 um and more: distance from the fovea (mm)", seeds, names, data,
        lambda m, u: m["tail"]["nearest_ge60_mm"], worst="min",
        limits=[("eyes with such a row within 0.85 mm", lambda v, u: v is not None and v < 0.85),
                ("eyes with such a row within 1.5 mm", lambda v, u: v is not None and v < 1.5),
                ("eyes in which it lies more than 0.05 mm nearer than in U", lambda v, u: v is not None and u is not None and v < u - 0.05)],
    )  # fmt: skip
    T["b3_widest_08"] = per_eye(
        "Widest row within 0.8 mm of the fovea (um)", seeds, names, data,
        lambda m, u: m["tail"]["widest_within_0.8_um"], fmt="{:.1f}", worst="max",
        limits=[("eyes with a row of 40 um and more within 0.8 mm", lambda v, u: v >= 40.0),
                ("eyes in which it is more than 10 % wider than in U", lambda v, u: v > 1.1 * u)],
    )  # fmt: skip
    T["b4_card_40"] = per_eye(
        "The package's anatomy card, nearest vessel over 40 um (DFD; target 0.2295, tolerance 0.0425, so two tolerances too near is below 0.1445)", seeds, names, data,
        lambda m, u: m["card"]["fovea_to_vessel_gt40um_dfd"], fmt="{:.3f}", worst="min",
        limits=[("eyes more than two tolerances too near", lambda v, u: v < 0.22946884002150664 - 2 * 0.042493752222940724),
                ("eyes more than one tolerance too near", lambda v, u: v < 0.22946884002150664 - 0.042493752222940724)],
    )  # fmt: skip
    T["b5_card_60"] = per_eye(
        "The package's anatomy card, nearest vessel over 60 um (DFD; target 0.3461, tolerance 0.0658, so two tolerances too near is below 0.2146)", seeds, names, data,
        lambda m, u: m["card"]["fovea_to_vessel_gt60um_dfd"], fmt="{:.3f}", worst="min",
        limits=[("eyes more than two tolerances too near", lambda v, u: v < 0.34614955607979236 - 2 * 0.06577432915088291)],
    )  # fmt: skip
    # c: held vessels
    for n in names:
        if n != "U":
            T[f"c_held_{n}"] = held_table(seeds, n, data)
    T["c_held_largest_change"] = per_eye(
        "Largest relative change of the flow of a channel of 0.485 mm2 and more of the unchanged eye, anywhere in the eye", seeds, [n for n in names if n != "U"], data,
        lambda m, u: m["held"]["held_flow_largest_relative_change_whole_eye"], fmt="{:.1e}", worst="max",
    )  # fmt: skip
    # d: directions of thin rows
    T["d1_thin_radial"] = per_eye(
        "Rows under 15 um between 0.8 and 1.5 mm: share of their length within 30 degrees of the radius (no direction: 0.33)", seeds, names, data,
        lambda m, u: m["thin_directions"]["within_30_deg_of_the_radius_0.8_to_1.5"], worst="max",
    )  # fmt: skip
    T["d2_thin_round"] = per_eye(
        "Rows under 15 um between 0.8 and 1.5 mm: share of their length more than 60 degrees off the radius (no direction: 0.33)", seeds, names, data,
        lambda m, u: m["thin_directions"]["more_than_60_deg_off_the_radius_0.8_to_1.5"], worst="max",
        limits=[("eyes above 0.50", lambda v, u: v > 0.5)],
    )  # fmt: skip
    # e: the drawn macula
    T["e1_density_inner"] = per_eye(
        "Drawn length per area between 0.8 and 1.5 mm (mm/mm2)", seeds, names, data,
        lambda m, u: m["density"]["mm_per_mm2_0.8_to_1.5"], worst="min",
        limits=[("eyes more than 5 % below the unchanged eye", relative_below(0.05)), ("eyes more than 10 % below", relative_below(0.10))],
    )  # fmt: skip
    T["e2_density_outer"] = per_eye(
        "Drawn length per area between 1.5 and 2 mm (mm/mm2)", seeds, names, data,
        lambda m, u: m["density"]["mm_per_mm2_1.5_to_2"], worst="min",
        limits=[("eyes more than 5 % below the unchanged eye", relative_below(0.05)), ("eyes more than 10 % below", relative_below(0.10))],
    )  # fmt: skip
    T["e3_void_inner"] = per_eye(
        "Tissue farther than 150 um from any drawn vessel, 0.8 to 1.5 mm (% of the tissue outside the planned zone)", seeds, names, data,
        lambda m, u: 100 * m["density"]["tissue_farther_than_150um_0.8_to_1.5"], worst="max",
        limits=[("eyes above 3 %", lambda v, u: v > 3.0)],
    )  # fmt: skip
    T["e4_void_outer"] = per_eye(
        "Tissue farther than 150 um from any drawn vessel, 1.5 to 2 mm (%)", seeds, names, data,
        lambda m, u: 100 * m["density"]["tissue_farther_than_150um_1.5_to_2"], worst="max",
        limits=[("eyes above 3 %", lambda v, u: v > 3.0)],
    )  # fmt: skip
    # f: what the stage was built for
    T["f1_supplying"] = per_eye(
        "Vessels of 20 um and more that run into the 3 mm field (described: 14 to 18)", seeds, names, data,
        lambda m, u: m["built_for"]["supplying"], fmt="{:.0f}", worst="max",
        limits=[("eyes within 14 to 18", lambda v, u: 14 <= v <= 18), ("eyes with fewer than in U", lambda v, u: v < u)],
    )  # fmt: skip
    T["f2_branches"] = per_eye(
        "Side branches per mm of a supplying vessel (about 8 by one reading of Yu 2010)", seeds, names, data,
        lambda m, u: m["built_for"]["side_branches_per_mm"], worst="min",
        limits=[("eyes with more than in U", lambda v, u: v > u)],
    )  # fmt: skip
    for key, real in (("0.8", "8.9 to 10.1"), ("1.0", "11.9 to 12.6"), ("1.2", "13.7 to 15.5")):
        T[f"f3_rows_{key}"] = per_eye(
            f"Rows across the circle of {key} mm, all", seeds, names, data,
            lambda m, u, key=key: m["built_for"][f"rows_on_{key}"], fmt="{:.0f}", worst="max",
            limits=[("eyes with fewer than in U", lambda v, u: v < u), ("eyes with at least a fifth fewer than in U", lambda v, u: v <= 0.8 * u)],
        )  # fmt: skip
        T[f"f4_rows15_{key}"] = per_eye(
            f"Rows of 15 um and more across the circle of {key} mm (vessels that stand out in real pictures: {real})", seeds, names, data,
            lambda m, u, key=key: m["built_for"][f"rows_on_{key}_ge15"], fmt="{:.0f}", worst="max",
            limits=[("eyes with fewer than in U", lambda v, u: v < u)],
        )  # fmt: skip
    T["f5_straight"] = per_eye(
        "Straight rows aimed at the fovea on the circle of 1.2 mm (spokes of real pictures, by another counter: 4.0)", seeds, names, data,
        lambda m, u: m["built_for"]["straight_radial_on_1.2"], fmt="{:.0f}", worst="max",
        limits=[("eyes with fewer than in U", lambda v, u: v < u), ("eyes with at most two thirds of U", lambda v, u: v <= 2 * u / 3)],
    )  # fmt: skip
    T["f6_crooked_thin"] = per_eye(
        "How crooked thin rows are: rows under 15 um on the circles of 0.6 to 1.2 mm, median distance from a straight line over 200 um (um rms)", seeds, names, data,
        lambda m, u: m["built_for"]["rms_um_lt15_median"], worst="min",
    )  # fmt: skip
    T["f7_crooked_15to20"] = per_eye(
        "The same for rows of 15 to 20 um (real lines that look 20 to 26 um wide: 4.4 to 5.7)", seeds, names, data,
        lambda m, u: m["built_for"]["rms_um_15to20_median"], worst="min",
    )  # fmt: skip
    # g
    for n in names:
        if n != "U":
            T[f"g_moves_{n}"] = moves_table(seeds, n, data)
    # h
    T["h1_crossings"] = per_eye(
        "Artery-vein crossings among rows of 15 um and more (average lumen) in the 3 mm field (graders: 17.2 +- 8.4; the capillary specification tolerates 10 to 28)", seeds, names, data,
        lambda m, u: m["labels"]["crossings_15"], fmt="{:.0f}", worst="min",
        limits=[("eyes below 10", lambda v, u: v < 10), ("eyes above 28", lambda v, u: v > 28), ("eyes outside 10 to 28", lambda v, u: v < 10 or v > 28)],
    )  # fmt: skip
    T["h2_kept_length"] = per_eye(
        "Kept length at the 15 um cut in the 3 mm field (mm/mm2; graders mark 4.4 thick, ROSE, Ma et al. 2021)", seeds, names, data,
        lambda m, u: m["labels"]["kept_mm_per_mm2_15"], worst="min",
        limits=[("eyes more than 10 % below the unchanged eye", relative_below(0.10))],
    )  # fmt: skip
    out = HERE / "tables"
    out.mkdir(exist_ok=True)
    for key, text in T.items():
        (out / f"{which}_{key}.md").write_text(text)
    (out / f"{which}_all.md").write_text(
        f"# Every table of the {'development' if which == 'dev' else 'judging'} eyes ({len(seeds)} eyes; variants {', '.join(names)})\n\n" + "\n".join(T.values())
    )
    results = {str(s): {n: data[s][n] for n in names if data[s].get(n) is not None} for s in seeds}
    (HERE / f"results_{which}.json").write_text(json.dumps(results))
    return T


if __name__ == "__main__":
    tables = build(sys.argv[1], sys.argv[2:])
    print(f"{len(tables)} tables written to tables/{sys.argv[1]}_*.md")
