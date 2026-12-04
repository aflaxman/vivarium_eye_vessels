"""The fit's own cost, taken on the CHECK parts: for every label that the fit rendered on a check part, the sum
over the cost statistics of (mean over the check pictures of (rendered - real of the same picture), over the SD
of the statistic between the real pictures of the fit part)^2.  The fit's rows are read as they are (numbers
only; ROSE-1's rows lie under octa/restricted/forms/fit/ and only means over scans are written here).

    python check_cost.py   -> out/check_cost.json, out/check_cost.md

A bootstrap over the check pictures (2000 draws) gives, for pairs of labels, how often the first has the lower
cost.  This is the fit's recipe (fit/log.md, 21:44) with the check part in the place of the fit part.
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FORMS = HERE.parents[1]
OCTA = FORMS.parent
FIT = FORMS / "fit" / "out"
RESTRICTED = OCTA / "restricted" / "forms" / "fit"
SCAN = ("ridge_over_V", "ridge_beading_cv", "wide_grain_cv", "wide_edge_um", "V_over_W")
REGION = ("ridge_over_W", "ridge_beading_cv")
SETS = {
    "rose1": (RESTRICTED / "check__rose1__self_w.jsonl", RESTRICTED / "real__rose1.jsonl", SCAN),
    "giarratano": (FIT / "check__giarratano__hand_w.jsonl", FORMS / "out" / "real__giarratano.jsonl", REGION),
    "octagon": (FIT / "check__octagon__self_w.jsonl", FIT / "real__octagon.jsonl", SCAN),
    "aroma": (FIT / "check__aroma__self_w.jsonl", FIT / "real__aroma.jsonl", SCAN),
}


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines()]


def differences(name: str) -> tuple[dict, dict, list]:
    """label -> statistic -> array over the check pictures of (rendered mean over seeds - real) / SD of the fit part."""
    check_path, real_path, stats = SETS[name]
    real = {r["key"]: r for r in load(real_path)}
    sd = {}
    for s in stats:
        values = [r[s] for r in real.values() if r.get("part") == "fit" and r.get(s) is not None]
        sd[s] = float(np.std(values, ddof=1))
    rows = defaultdict(lambda: defaultdict(list))
    for r in load(check_path):
        if r["label"].startswith("truth") or r["label"].split(":")[0] in ("A", "B"):
            continue
        rows[r["label"]][r["key"]].append(r)
    keys = sorted({k for label in rows for k in rows[label]})
    assert all(real[k]["part"] == "check" for k in keys), "a picture outside the check part"
    out = {}
    for label, by_key in rows.items():
        entry = {}
        for s in stats:
            d = []
            for key in keys:
                vals = [r[s] for r in by_key.get(key, []) if r.get(s) is not None]
                ref = real[key].get(s)
                d.append((float(np.mean(vals)) - ref) / sd[s] if vals and ref is not None else np.nan)
            entry[s] = np.array(d)
        out[label] = entry
    return out, sd, keys


def cost(entry: dict, index: np.ndarray | None = None, drop: tuple = ()) -> float:
    total = 0.0
    for s, d in entry.items():
        if s in drop:
            continue
        values = d if index is None else d[index]
        total += float(np.nanmean(values)) ** 2
    return total


def main() -> None:
    rng = np.random.default_rng(20261204)
    result, text = {}, ["# The fit's cost on the check parts (out of sample)", ""]
    sets = {name: differences(name) for name in SETS}
    for name, (diff, sd, keys) in sets.items():
        stats = SETS[name][2]
        text += [f"## {name}: {len(keys)} check pictures; miss in SD between the real pictures of the fit part", "", "| label | " + " | ".join(stats) + " | cost | cost without the edge |", "|---|" + "---|" * (len(stats) + 2)]
        result[name] = {}
        for label in sorted(diff, key=lambda l: cost(diff[l])):
            entry = diff[label]
            row = {s: float(np.nanmean(entry[s])) for s in stats}
            row["cost"], row["cost_without_edge"] = cost(entry), cost(entry, drop=("wide_edge_um",))
            result[name][label] = row
            text.append(f"| {label} | " + " | ".join(f"{row[s]:+.2f}" for s in stats) + f" | {row['cost']:.2f} | {row['cost_without_edge']:.2f} |")
        text.append("")
    # the AngioVue's cost as the fit sums it: ROSE-1 scans and Giarratano regions with the same numbers
    both = sorted(set(sets["rose1"][0]) & set(sets["giarratano"][0]))
    text += ["## AngioVue: ROSE-1 check scans + Giarratano check regions (the fit's sum)", "", "| label | cost | without the edge |", "|---|---|---|"]
    result["angiovue"] = {}
    for label in sorted(both, key=lambda l: cost(sets["rose1"][0][l]) + cost(sets["giarratano"][0][l])):
        a, b = sets["rose1"][0][label], sets["giarratano"][0][label]
        result["angiovue"][label] = {"cost": cost(a) + cost(b), "cost_without_edge": cost(a, drop=("wide_edge_um",)) + cost(b)}
        text.append(f"| {label} | {result['angiovue'][label]['cost']:.2f} | {result['angiovue'][label]['cost_without_edge']:.2f} |")
    text.append("")
    # bootstrap over the check pictures: how often is the first label's cost the lower one
    pairs = [("fit:LN-D17", "fit:W-D17"), ("fit:LN-D17", "fit:W-I1"), ("fit:LN-D17", "fit8:W-D17"), ("fit:LN-D17", "fit8:W-I1"), ("fit:LN-D17", "ne:W-D17"), ("fit:LN-D17", "ne:W-I1"), ("spec", "ne:W-D17"), ("spec", "ne:W-I1"), ("ne:W-D17", "ne:W-I1"), ("fit8:W-D17", "fit8:W-I1")]
    text += ["## Bootstrap over the check pictures (2000 draws): share of draws in which the first label has the lower cost", "", "| pair | AngioVue (scans + regions) | without the edge | ROSE-1 alone | Giarratano alone | OCTAGON | OCTAGON without the edge | AROMA |", "|---|---|---|---|---|---|---|---|"]
    result["bootstrap"] = {}
    n = {name: len(sets[name][2]) for name in sets}
    draws = {name: rng.integers(0, n[name], size=(2000, n[name])) for name in sets}
    for first, second in pairs:
        cells = {}

        def share(names: tuple, drop: tuple = ()) -> float | None:
            if any(first not in sets[x][0] or second not in sets[x][0] for x in names):
                return None
            wins = 0
            for i in range(2000):
                ca = sum(cost(sets[x][0][first], draws[x][i], drop) for x in names)
                cb = sum(cost(sets[x][0][second], draws[x][i], drop) for x in names)
                wins += ca < cb
            return wins / 2000.0

        cells["angiovue"] = share(("rose1", "giarratano"))
        cells["angiovue_without_edge"] = share(("rose1", "giarratano"), ("wide_edge_um",))
        cells["rose1"] = share(("rose1",))
        cells["giarratano"] = share(("giarratano",))
        cells["octagon"] = share(("octagon",))
        cells["octagon_without_edge"] = share(("octagon",), ("wide_edge_um",))
        cells["aroma"] = share(("aroma",))
        result["bootstrap"][f"{first} < {second}"] = cells
        text.append(f"| {first} lower than {second} | " + " | ".join("-" if v is None else f"{v:.2f}" for v in cells.values()) + " |")
    (HERE.parent / "out" / "check_cost.json").write_text(json.dumps(result, indent=1) + "\n")
    (HERE.parent / "out" / "check_cost.md").write_text("\n".join(text) + "\n")
    print("\n".join(text))


if __name__ == "__main__":
    main()
