"""The holes over the eyes: from rec/gaps/e*.json and e*.npz (jd_gaps.py) to work/gaps_summary.json and a table.

The closed spaces of the superficial bed are held to a rule made after Krawitz and others 2018 AS THE COORDINATOR'S
NOTE GIVES IT (I did not read the paper): a space counts as "far above" when its area AND its minor axis are more than
2 SD above the mean of the spaces at its distance from the margin of the avascular zone. Two yardsticks, both on the
graph: (i) the mean and SD of the DELIVERED networks of all the eyes pooled, by distance from the declared outline (bins
of 100 um to 1 mm, of 250 um beyond), applied to every state; (ii) the mean and SD of the same eye in the same state.
The share is the area of the spaces far above over the area of all closed spaces of the region.   python jd_gapsum.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

J = Path(__file__).resolve().parents[1]
STATES = ("delivered", "bedfirst", "before", "after")
EDGES = np.r_[np.arange(0.0, 1.0001, 0.1), np.arange(1.25, 3.51, 0.25), 99.0]
REGIONS = {"within 300 um of the zone": (0.0, 0.3), "within 1000 um of the zone": (0.0, 1.0), "1000 to 2500 um from the zone": (1.0, 2.5)}


def stats(values: list[float]) -> dict:
    v = np.asarray(values, float)
    if len(v) == 0:
        return {}
    return {"n": int(len(v)), "median": round(float(np.median(v)), 2), "mean": round(float(v.mean()), 2), "sd": round(float(v.std(ddof=1)), 2) if len(v) > 1 else 0.0, "least": round(float(v.min()), 2), "most": round(float(v.max()), 2)}


def main() -> None:
    records = {int(p.stem[1:]): json.loads(p.read_text()) for p in sorted((J / "rec" / "gaps").glob("e*.json"))}
    tables = {eye: np.load(J / "rec" / "gaps" / f"e{eye}.npz") for eye in records}
    eyes = sorted(records)
    out: dict = {"eyes": eyes}
    # ---- the largest gap, by view and window
    for view in ("superficial", "all beds"):
        block: dict = {}
        for window in ("6 mm at the fovea", "4 mm about (0.5, 0)", "3 mm at the fovea"):
            row: dict = {}
            for state in STATES:
                values = [records[e]["views"][view][window][state]["largest_gap_um"] for e in eyes if state in records[e]["views"][view][window]]
                row[state] = stats(values)
                second = [records[e]["views"][view][window][state]["three_largest (um, x, y)"] for e in eyes if state in records[e]["views"][view][window]]
                row[state]["second_largest_median"] = round(float(np.median([s[1][0] for s in second if len(s) > 1])), 1) if second else None
                row[state]["third_largest_median"] = round(float(np.median([s[2][0] for s in second if len(s) > 2])), 1) if second else None
            made = [records[e]["views"][view][window]["the_largest_gap_after_was_made_by"] for e in eyes]
            row["the largest gap of order A was made by"] = {k: made.count(k) for k in sorted(set(made))}
            made_b = [records[e]["views"][view][window].get("the_largest_gap_of_order_B_was_made_by") for e in eyes if "bedfirst" in records[e]["states"]]
            row["the largest gap of order B was made by"] = {k: made_b.count(k) for k in sorted(set(made_b))}
            for a_, b_ in (("delivered", "after"), ("bedfirst", "after"), ("before", "after"), ("delivered", "bedfirst")):
                grew = [records[e]["views"][view][window][b_]["largest_gap_um"] - records[e]["views"][view][window][a_]["largest_gap_um"] for e in eyes if a_ in records[e]["states"] and b_ in records[e]["states"]]
                row[f"eyes in which the largest gap is more than 20 um wider in '{b_}' than in '{a_}'"] = [int(sum(g > 20 for g in grew)), len(grew)]
            for key in ("before_to_after", "bedfirst_to_after", "delivered_to_bedfirst"):
                found = [(e, records[e]["views"][view][window].get(f"largest_gap_about_a_place_emptied_from_{key}")) for e in eyes]
                row[f"largest gap about a place emptied, {key}: by eye (um)"] = {e: (None if f is None else f["um"]) for e, f in found}
                row[f"largest gap about a place emptied, {key}"] = stats([f["um"] for _, f in found if f is not None])
            block[window] = row
        for key in ("before_to_after", "bedfirst_to_after", "delivered_to_bedfirst", "delivered_to_before"):
            name = f"gaps_about_the_parts_emptied_from_{key} (6 mm field, one circle per part)"
            got = [records[e]["views"][view][name] for e in eyes if name in records[e]["views"][view]]
            if got:
                block[f"per 6 mm field, {key}"] = {"eyes": len(got), "parts emptied: median (least to most)": [float(np.median([g["parts"] for g in got])), min(g["parts"] for g in got), max(g["parts"] for g in got)],
                                                   "gaps wider than 150 um about them: median (least to most); eyes with one": [float(np.median([g["wider_than_150um"] for g in got])), min(g["wider_than_150um"] for g in got), max(g["wider_than_150um"] for g in got), int(sum(g["wider_than_150um"] > 0 for g in got))],
                                                   "wider than 200 um": [float(np.median([g["wider_than_200um"] for g in got])), min(g["wider_than_200um"] for g in got), max(g["wider_than_200um"] for g in got), int(sum(g["wider_than_200um"] > 0 for g in got))],
                                                   "wider than 250 um": [float(np.median([g["wider_than_250um"] for g in got])), min(g["wider_than_250um"] for g in got), max(g["wider_than_250um"] for g in got), int(sum(g["wider_than_250um"] > 0 for g in got))]}
        far: dict = {}
        for region in ("ring 0.5 to 1.5 mm", "ring 1.5 to 3.0 mm", "the 6 mm field"):
            far[region] = {state: {um: stats([100 * records[e]["views"][view]["share_of_the_tissue_far_from_every_centre_line"][state][region][f"farther_than_{um}um"] for e in eyes if state in records[e]["states"]]) for um in (30, 50, 75)} for state in STATES}
        block["share of the tissue far from every centre line, %"] = far
        out[view] = block
    # ---- the closed spaces
    pooled = {k: np.concatenate([tables[e][f"delivered_{k}"] for e in eyes if f"delivered_{k}" in tables[e].files]) for k in ("area", "minor", "zone", "width")}
    which = np.digitize(pooled["zone"], EDGES) - 1
    ref = {}
    for b in range(len(EDGES) - 1):
        m = which == b
        if m.sum() >= 30:
            ref[b] = (float(pooled["area"][m].mean()), float(pooled["area"][m].std()), float(pooled["minor"][m].mean()), float(pooled["minor"][m].std()), int(m.sum()))
    out["closed spaces: yardstick of the delivered networks (distance bin mm: mean area um2, SD, mean minor axis um, SD, spaces)"] = {
        f"{EDGES[b]:.2f}-{EDGES[b + 1]:.2f}": [round(1e6 * r[0]), round(1e6 * r[1]), round(1e3 * r[2], 1), round(1e3 * r[3], 1), r[4]] for b, r in ref.items()}
    spaces: dict = {}
    for state in STATES:
        rows = {name: {"pooled yardstick: share of area %": [], "pooled yardstick: spaces": [], "own yardstick: share of area %": [], "own yardstick: spaces": [], "largest space mm2": [], "largest minor axis um": []} for name in REGIONS}
        for e in eyes:
            if f"{state}_area" not in tables[e].files:
                continue
            area, minor, zone = (tables[e][f"{state}_{k}"] for k in ("area", "minor", "zone"))
            b = np.digitize(zone, EDGES) - 1
            far_pooled = np.zeros(len(area), bool)
            far_own = np.zeros(len(area), bool)
            for k in np.unique(b):
                m = b == k
                if k in ref:
                    far_pooled[m] = (area[m] > ref[k][0] + 2 * ref[k][1]) & (minor[m] > ref[k][2] + 2 * ref[k][3])
                if m.sum() >= 20:
                    far_own[m] = (area[m] > area[m].mean() + 2 * area[m].std()) & (minor[m] > minor[m].mean() + 2 * minor[m].std())
            for name, (lo, hi) in REGIONS.items():
                r = (zone >= lo) & (zone < hi)
                if r.sum() == 0:
                    continue
                rows[name]["pooled yardstick: share of area %"].append(100 * float(area[r & far_pooled].sum() / area[r].sum()))
                rows[name]["pooled yardstick: spaces"].append(int((r & far_pooled).sum()))
                rows[name]["own yardstick: share of area %"].append(100 * float(area[r & far_own].sum() / area[r].sum()))
                rows[name]["own yardstick: spaces"].append(int((r & far_own).sum()))
                rows[name]["largest space mm2"].append(float(area[r].max()))
                rows[name]["largest minor axis um"].append(1000 * float(minor[r].max()))
        spaces[state] = {name: {k: stats(v) for k, v in row.items()} for name, row in rows.items()}
    out["closed spaces of the superficial bed"] = spaces
    (J / "work" / "gaps_summary.json").write_text(json.dumps(out, indent=1) + "\n")
    lines = [f"# The holes, {len(eyes)} eyes {eyes} (code/jd_gapsum.py)\n"]
    for view in ("superficial", "all beds"):
        lines.append(f"\n## view: {view}\n")
        lines.append("| window | largest gap um, median (least to most): delivered | order B | before | order A | second and third largest of order A / of order B (medians) | order A's largest made by | order B's largest made by |")
        lines.append("|---|---|---|---|---|---|---|---|")
        for window, row in out[view].items():
            if not isinstance(row, dict) or "after" not in row:
                continue

            def f(s):
                return f"{s['median']:.0f} ({s['least']:.0f} to {s['most']:.0f})" if s else "-"

            lines.append(f"| {window} | {f(row['delivered'])} | {f(row['bedfirst'])} | {f(row['before'])} | {f(row['after'])} | {row['after'].get('second_largest_median')}, {row['after'].get('third_largest_median')} / {row['bedfirst'].get('second_largest_median')}, {row['bedfirst'].get('third_largest_median')} | "
                         f"{row['the largest gap of order A was made by']} | {row['the largest gap of order B was made by']} |")
        for key, value in out[view].items():
            if key.startswith("per 6 mm field"):
                lines.append(f"- {key}: {value}")
        lines.append("")
        lines.append("| region | farther than 30 um from every centre line, % of the tissue, mean +- SD (least to most): delivered | order B | before | order A | farther than 50 um: delivered / B / before / A | farther than 75 um |")
        lines.append("|---|---|---|---|---|---|---|")
        for region, row in out[view]["share of the tissue far from every centre line, %"].items():
            def g(s):
                return f"{s['mean']:.2f} +- {s['sd']:.2f} ({s['least']:.2f} to {s['most']:.2f})" if s else "-"

            lines.append(f"| {region} | {g(row['delivered'][30])} | {g(row['bedfirst'][30])} | {g(row['before'][30])} | {g(row['after'][30])} | " + " / ".join(f"{row[s][50]['mean']:.2f}" if row[s][50] else "-" for s in STATES) + " | "
                         + " / ".join(f"{row[s][75]['mean']:.3f}" if row[s][75] else "-" for s in STATES) + " |")
    lines.append("\n## closed spaces of the superficial bed\n")
    lines.append("| state | region | pooled yardstick: share of the area in spaces far above, %, median (least to most) | such spaces per field, median (most) | own yardstick: share % | spaces | largest space mm2, median (most) | largest minor axis um, median (most) |")
    lines.append("|---|---|---|---|---|---|---|---|")
    for state in STATES:
        for name, row in spaces[state].items():
            if not row["largest space mm2"]:
                continue
            a, n, o, on, big, mi = (row[k] for k in ("pooled yardstick: share of area %", "pooled yardstick: spaces", "own yardstick: share of area %", "own yardstick: spaces", "largest space mm2", "largest minor axis um"))
            lines.append(f"| {state} | {name} | {a['median']:.2f} ({a['least']:.2f} to {a['most']:.2f}) | {n['median']:.0f} ({n['most']:.0f}) | {o['median']:.2f} ({o['least']:.2f} to {o['most']:.2f}) | {on['median']:.0f} ({on['most']:.0f}) | "
                         f"{big['median']:.3f} ({big['most']:.3f}) | {mi['median']:.0f} ({mi['most']:.0f}) |")
    (J / "work" / "gaps_tables.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
