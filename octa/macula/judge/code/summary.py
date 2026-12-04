"""The judge's table: every quantity by itself, real beside the network as specified, dissolve and branches,
over the eyes measured (out/<design>_<seed>.json by the harness; out/own_checks.json by the judge's own code).

    python3 code/summary.py            -> out/summary.md, out/summary.json      (plain Python)

A cell: mean over the eyes (SD between eyes). "Nearest": the column whose mean lies nearest the real value; when
the distance of the next column does not differ from it by twice the standard error of the difference eye by
eye, both are named ("a = b"). No row is added to another.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

J = Path(__file__).resolve().parents[1]
EYES = (6001, 6002, 6003, 6004, 6103, 6104)
DESIGNS = ("spec", "dissolve", "branches")
TITLES = {"spec": "as specified", "dissolve": "dissolve", "branches": "branches"}
CIRCLES = ("0.60", "0.80", "1.00", "1.20")

res = {}
for d in DESIGNS:
    for e in EYES:
        p = J / "out" / f"{d}_{e}.json"
        if p.exists():
            res[(d, e)] = json.loads(p.read_text())
own_path = J / "out" / "own_checks.json"
own = json.loads(own_path.read_text()) if own_path.exists() else {}
real = json.loads((J / "harness" / "real_reference.json").read_text())


def mean(v):
    v = [x for x in v if x is not None and not (isinstance(x, float) and math.isnan(x))]
    return sum(v) / len(v) if v else None


def sd(v):
    v = [x for x in v if x is not None]
    if len(v) < 2:
        return None
    m = sum(v) / len(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def shots(r, device, form="VL"):
    try:
        return r["pictures"]["devices"][device][form]
    except KeyError:
        return []


def pic(row):
    return lambda r, device: mean([s["rows"].get(row) for s in shots(r, device)])


def per_eye(f, design, *args):
    out = {}
    for e in EYES:
        r = res.get((design, e))
        if r is None:
            continue
        try:
            v = f(r, *args)
        except (KeyError, TypeError, IndexError):
            v = None
        if v is not None:
            out[e] = v
    return out


def cell(values: dict, digits: int) -> str:
    v = list(values.values())
    if not v:
        return "-"
    m, s = mean(v), sd(v)
    return f"{m:.{digits}f}" + (f" ({s:.{digits}f})" if s is not None else "")


def nearest(columns: dict, target: float | None, lower_is_better: bool = False, upper: float | None = None, lower: float | None = None) -> str:
    """columns: design -> {eye: value}. target: the real value (or None with a range lower..upper)."""
    def dist(x):
        if target is not None:
            return abs(x - target)
        if lower is not None and x < lower:
            return lower - x
        if upper is not None and x > upper:
            return x - upper
        return 0.0
    have = {d: v for d, v in columns.items() if v}
    if len(have) < 2:
        return "-"
    means = {d: dist(mean(list(v.values()))) for d, v in have.items()}
    order = sorted(means, key=lambda d: means[d])
    best = order[0]
    names = [best]
    for other in order[1:]:
        eyes = sorted(set(have[best]) & set(have[other]))
        diffs = [dist(have[other][e]) - dist(have[best][e]) for e in eyes]
        if len(diffs) < 2:
            continue
        m, s = mean(diffs), sd(diffs)
        se = (s or 0.0) / math.sqrt(len(diffs))
        if means[other] - means[best] <= 1e-12 or m <= 2.0 * se:
            names.append(other)
    if target is None and all(means[d] == 0.0 for d in names):
        return "inside: " + ", ".join(TITLES[d] for d in order if means[d] == 0.0)
    return " = ".join(TITLES[d] for d in names) if len(names) < len(have) else "no difference"


lines: list[str] = []
data: dict = {}


def row(label: str, real_text: str, f, digits: int, target=None, args=(), lower=None, upper=None, note: str = "") -> None:
    columns = {d: per_eye(f, d, *args) for d in DESIGNS}
    data[label] = {"real": real_text, **{d: columns[d] for d in DESIGNS}}
    verdict = nearest(columns, target, lower=lower, upper=upper) if (target is not None or lower is not None or upper is not None) else "-"
    data[label]["nearest"] = verdict
    lines.append(f"| {label} | {real_text} | " + " | ".join(cell(columns[d], digits) for d in DESIGNS) + f" | {verdict}{(' ' + note) if note else ''} |")


def header(title: str) -> None:
    n = {d: len([1 for e in EYES if (d, e) in res]) for d in DESIGNS}
    lines.extend(["", f"### {title}", "", "| quantity | real, or what is published | as specified | dissolve | branches | nearest |", "|---|---|---|---|---|---|"])


def real_row(device: str, name: str):
    r = real["pictures"][device]["rows"][name]
    return r["median"], r["sd"]


def circle_rows(label: str, getter, real_block: dict | None, digits: int = 1) -> None:
    """Four circles in one row; nearest: on how many circles each column lies nearest (no sum over circles)."""
    for device, dev_name in (("angiovue_3mm", "AngioVue"), ("triton_3mm", "Triton")):
        columns = {d: {c: per_eye(lambda r, c=c: mean([getter(s, c) for s in shots(r, device)]), d) for c in CIRCLES} for d in DESIGNS}
        rb = real_block[device] if real_block else None
        real_text = " / ".join(f"{rb[c]['mean']:.1f} +- {rb[c]['sd']:.1f}" for c in CIRCLES) if rb else "-"
        wins = {d: 0 for d in DESIGNS}
        for c in CIRCLES:
            if rb is None:
                continue
            v = nearest({d: columns[d][c] for d in DESIGNS}, rb[c]["mean"])
            for d in DESIGNS:
                if TITLES[d] in v.split(" = "):
                    wins[d] += 1
        verdict = ("; ".join(f"{TITLES[d]} on {wins[d]} of 4" for d in DESIGNS if wins[d]) or "no difference on any circle") if rb else "-"
        full = f"{label}, {dev_name}"
        data[full] = {"real": real_text, **{d: columns[d] for d in DESIGNS}, "nearest": verdict}
        lines.append(f"| {full} (circles of 0.6 / 0.8 / 1.0 / 1.2 mm) | {real_text} | " + " | ".join(" / ".join((f"{mean(list(columns[d][c].values())):.{digits}f}" if columns[d][c] else "-") for c in CIRCLES) for d in DESIGNS) + f" | {verdict} |")


# ----------------------------------------------------------------------------------------------- pictures
eyes_n = {d: [e for e in EYES if (d, e) in res] for d in DESIGNS}
lines.append(f"Eyes measured: " + "; ".join(f"{TITLES[d]} {eyes_n[d]}" for d in DESIGNS) + ". Form VL; eye 6001 two acquisitions (their mean), the others one.")
for device, dev_name in (("angiovue_3mm", "AngioVue 3 mm (real: ROSE-1 training, 30 scans, numbers only)"), ("triton_3mm", "Triton 3 mm (real: OCTAGON, 36 eyes)")):
    header(f"Pictures, superficial slab, {dev_name}: the rows at equal length of line and the alignment")
    for name, digits in (("closed share at the cut that leaves 15 mm/mm2 of line", 3), ("share of the line in links at 14 mm/mm2", 3), ("largest piece, share of the line, at 15 mm/mm2", 3), ("alignment between strands (300 um blocks, 0.3 W)", 3)):
        m, s = real_row(device, name)
        row(f"{name}, {dev_name.split(' ')[0]}", f"{m:.3f} ({s:.3f})", pic(name), digits, target=m, args=(device,))
    at_cut = {"angiovue_3mm": 0.076, "triton_3mm": 0.157}[device]
    row(f"closed share computed at that cut itself (the judge's code), {dev_name.split(' ')[0]}", f"{at_cut:.3f} (median; the continuity verification's reading of the real pictures)",
        lambda r, device=device: (own.get(r["name"], {}).get("picture", {}).get(device, {}).get("mine", {}) or {}).get("computed at the cut itself"), 3, target=at_cut)
    header(f"Pictures, {dev_name.split(' ')[0]}: rows that read brightness against white (they move with the instrument's open numbers; weak)")
    for name, digits in (("the cut that leaves 15 mm/mm2 of line (W)", 3), ("length of line at 0.5 W (mm/mm2)", 1), ("rater's closed share (picture enlarged twice, cut 0.4 W)", 3), ("beading: SD over the mean brightness along a line", 3), ("floor level (W)", 3), ("tracer (0.25 W): free ends per mm", 1)):
        m, s = real_row(device, name)
        row(f"{name}, {dev_name.split(' ')[0]}", f"{m:.{digits}f} ({s:.{digits}f})", pic(name), digits, target=m, args=(device,))
header("Pictures: vessels on circles about the fovea (per whole circle)")
circle_rows("spokes among all crossings (spokes.py)", lambda s, c: s["spokes"]["spokes"][c], real["spokes"] and {d: real["spokes"][d]["spokes"] for d in real["spokes"]})
circle_rows("straight radial lines among all crossings (mycount.py)", lambda s, c: s["mycount"]["spokes"][c], {d: real["mycount"][d]["spokes"] for d in real["mycount"]})
circle_rows("vessels that stand out from the local bed (spokes.py)", lambda s, c: s["spokes"]["stand_out"][c], {d: real["spokes"][d]["stand_out"] for d in real["spokes"]})
circle_rows("bright lines at or above 0.60 of the plateau (mycount.py; a fixed share of white)", lambda s, c: s["mycount"]["T 0.60"][c], {d: real["mycount"][d]["T 0.60"] for d in real["mycount"]})
circle_rows("bright lines at or above 0.50 of the plateau (mycount.py; a fixed share of white)", lambda s, c: s["mycount"]["T 0.50"][c], {d: real["mycount"][d]["T 0.50"] for d in real["mycount"]})
circle_rows("all crossings (spokes.py)", lambda s, c: s["spokes"]["crossings"][c], {d: real["spokes"][d]["crossings"] for d in real["spokes"]})
for device, dev_name in (("angiovue_3mm", "AngioVue"), ("triton_3mm", "Triton")):
    wc = real["spokes"][device]["width_classes_1.2mm"]
    thin_real = wc["under 22"]["mean"] + wc["22 to 26"]["mean"]
    wide_real = wc["26 to 30"]["mean"] + wc["30 to 36"]["mean"] + wc["36 and more"]["mean"]
    row(f"on the 1.2 mm circle, those that stand out and look under 26 um wide, {dev_name}", f"{thin_real:.1f}", lambda r, device=device: mean([s["spokes"]["width_classes_1.2mm"]["under 22"] + s["spokes"]["width_classes_1.2mm"]["22 to 26"] for s in shots(r, device) if s["spokes"]["width_classes_1.2mm"]]), 1, target=thin_real)
    row(f"the same, 26 um and wider, {dev_name}", f"{wide_real:.1f}", lambda r, device=device: mean([sum(s["spokes"]["width_classes_1.2mm"][k] for k in ("26 to 30", "30 to 36", "36 and more")) for s in shots(r, device) if s["spokes"]["width_classes_1.2mm"]]), 1, target=wide_real)

# ----------------------------------------------------------------------------------------------- network
header("Network (read from the network alone; superficial slab; ring of 0.5 to 1.4 mm unless said)")
N = lambda *keys: (lambda r: _get(r["network"], keys))


def _get(block, keys):
    for k in keys:
        block = block[k]
    return block


for name in ("under 12", "12 to 15", "15 to 20", "20 to 25", "25 and more"):
    row(f"drawn vessels of {name} um of lumen (mm/mm2)", "no measurement by lumen", N("slab", "drawn_by_lumen_mm_per_mm2", name), 2)
row("drawn vessels, all (mm/mm2)", "-", N("slab", "drawn_mm_per_mm2"), 2)
row("capillaries of the three beds in the slab (mm/mm2)", "rule of the study: no higher than as specified (tracings of real regions: 24 to 25 of centre line)", N("slab", "capillaries_mm_per_mm2"), 1)
row("bed of the nerve fibre layer in the slab (mm/mm2)", "about 2 by the specification's own rule (the generator's fault, nobody's here)", N("slab", "nerve_fibre_bed_mm_per_mm2"), 1)
for c in ("1.00", "1.20"):
    for key, text in (("all", "all"), ("of 15 um and more", "15 um and more"), ("of 20 um and more", "20 um and more"), ("of 25 um and more", "25 um and more")):
        row(f"drawn pieces across the {float(c):g} mm circle: {text}", "vessels that stand out in real pictures: 11.9 to 12.6 on 1.0 mm, 13.7 to 15.5 on 1.2 mm; 9.6 of them look 26 um or wider on 1.2 mm" if key == "all" else "-", N("circles", c, key), 1)
row("supplying vessels of 20 um and more across the 1.5 mm circle: all", "14 to 18 (two abstracts; no count on a circle)", N("branching", "both", "vessels_of_20um_and_more_into_the_field"), 1, lower=14, upper=18)
row("the same: arterial", "7 to 9", N("branching", "arterial", "vessels_of_20um_and_more_into_the_field"), 1, lower=7, upper=9)
row("drawn side branches per mm of a supplying arteriole", "about 8 forks per mm if each of Yu's generations is a side branch (assumed)", N("branching", "arterial", "drawn_side_branches_per_mm"), 1, target=8.0)
row("forks with a drawn branch per 1.2 mm of a supplying arteriole", "about 10 generations (Yu 2010, abstract)", N("branching", "arterial", "generations_per_1.2mm_drawn_forks"), 1, target=10.0)
row("forks of any kind per 1.2 mm", "about 10", N("branching", "arterial", "generations_per_1.2mm_any_fork"), 1, target=10.0)
row("Strahler orders dropped along 1.2 mm of a supplying arteriole (drawn vessels)", "3.5 (one reading of Yu 2010)", N("branching", "arterial", "orders_dropped_drawn_mean"), 1, target=3.5)
row("order at entry with the network's own arterioles", "3.5 by the other reading", N("branching", "arterial", "order_at_entry_all_of_the_kind_mean"), 1, target=3.5)
row("arterial pieces that close a loop (in no tree)", "0 in a tree", N("branching", "arterial_pieces_in_no_tree"), 0, target=0.0)
header("Labels (3 x 3 mm; an arteriole or venule of the labels: a drawn piece of 15 um of average lumen and more)")
row("labelled length (mm/mm2), beside ROSE-O", "4.4 (ROSE-O, labelled vessels drawn 3 px or wider; published statistics)", N("labels", "kept_length_mm_per_mm2"), 2, target=4.4)
row("the same, beside OCTA-500", "2.8 (OCTA-500, 'large vessel'; published statistics, the set is not opened)", N("labels", "kept_length_mm_per_mm2"), 2, target=2.8)
row("artery-vein crossings among labelled vessels", "17.2 +- 8.4 marked (ROSE-O); tolerance of G1: 10 to 28", N("labels", "crossings_among_kept"), 1, target=17.2)
row("bifurcations, every branch labelled", "80.5 +- 18.5 marked (ROSE-O)", N("labels", "bifurcations_all_branches_kept"), 0, target=80.5)
row("bifurcations, the parent labelled", "80.5 +- 18.5", N("labels", "bifurcations_parent_kept"), 0, target=80.5)
row("labelled length at a cut of 20 um (mm/mm2)", "-", N("labels", "kept_length_at_20um_mm_per_mm2"), 2)
row("crossings at a cut of 20 um", "-", N("labels", "crossings_among_kept_at_20um"), 1)
row("labelled arteries across the 1.2 mm circle", "about 7 to 9 pairs (abstracts)", N("labels", "kept_across_1.2mm_arteries"), 1)
row("labelled veins across the 1.2 mm circle", "-", N("labels", "kept_across_1.2mm_veins"), 1)
row("crossings of any drawn artery with any drawn vein", "-", N("labels", "crossings_among_all_drawn"), 0)
row("thinner drawn vessels where they leave a labelled one, per mm2 of ring: arterial", "9 to 11.6 published (An 2020, Cabral 2022); tolerance of E6: 7 to 13", N("labels", "pathways_per_mm2_arterial"), 1, lower=7.0, upper=13.0)
row("the same: venous", "10 to 11 published; tolerance 7 to 13", N("labels", "pathways_per_mm2_venous"), 1, lower=7.0, upper=13.0)
header("Where the beds hang on the drawn vessels (field proper)")
row("places on drawn arteries per mm2", "no measurement", N("places", "arterial", "per_mm2"), 1)
row("share of them on drawn arteries under 15 um", "-", N("places", "arterial", "share_on_drawn_vessels_under_15um"), 2)
row("places on drawn veins per mm2", "no measurement", N("places", "venous", "per_mm2"), 1)
row("share of them on drawn veins under 15 um", "-", N("places", "venous", "share_on_drawn_vessels_under_15um"), 2)
row("shortest way from a drawn artery through a piece of the three beds to a drawn vein (mm, median)", "no measurement (447 um from arteriole to a capillary at the zone, for scale)", N("ways", "vessels that are not drawn only", "three beds", "median_mm"), 2)

# ----------------------------------------------------------------------------------------------- flow
header("Flow (the judge's solve of round 2, case A: the demand of the tissue enters at the nearest arterial root; stems and branches are solved with the beds)")
F = lambda name: (lambda r: r["flow"]["rows"][name])


def by_role(key, index=None):
    def f(r):
        block = own[r["name"]]["flow"]["mine"]["capillary = under 10 um and no stem or branch"][key]
        return block if index is None else block[index]
    return f


row("F3 speed of red cells within 0.75 mm of the fovea, mean (mm/s), as the harness counts capillaries", "1.18 to 1.49; tolerance 1.0 to 1.6", F("F3 speed of red cells there (mm/s): mean"), 2, lower=1.0, upper=1.6)
row("F3 speed, mean (mm/s), without stems and branches among the capillaries (the judge's code)", "1.0 to 1.6", by_role("F3 within 0.75 mm, three beds: vessels; flow per vessel (pL/s); speed mean; median (mm/s)", 2), 2, lower=1.0, upper=1.6)
row("F3 flow per capillary there (pL/s), without stems and branches", "19.9 +- 25 %: 14.9 to 24.9", by_role("F3 within 0.75 mm, three beds: vessels; flow per vessel (pL/s); speed mean; median (mm/s)", 1), 1, lower=14.9, upper=24.9)
for k, bed in enumerate(("superficial", "intermediate", "deep")):
    limit = 0.95 if bed == "deep" else 0.90
    row(f"F4 SD over mean of capillary speed, {bed} bed, as the harness counts", f"0.50 measured; at most {limit}", F(f"F4 SD over mean of capillary speed per vessel, {bed} bed"), 2, upper=limit, lower=0.0)
    row(f"F4 {bed} bed, without stems and branches among the capillaries (the judge's code)", f"at most {limit}", by_role("F4 SD over mean of speed per vessel: superficial, intermediate, deep", k), 2, upper=limit, lower=0.0)
    row(f"F5 share of the capillary length below a tenth of the mean speed, {bed} bed (without stems and branches)", "at most 0.06", by_role("F5 share of length below a tenth of the mean speed", k), 3, upper=0.06, lower=0.0)
row("F6 speed in the deep bed over that in the two above, as the harness counts", "0.7 +- 0.15", F("F6 speed in the deep bed over that in the two beds above"), 2, lower=0.55, upper=0.85)
row("F6 without stems and branches among the capillaries (the judge's code)", "0.55 to 0.85", by_role("F6 deep over the two above (means by length)"), 2, lower=0.55, upper=0.85)
row("F7 pressure the solve needs at the arterial roots (mmHg, weighted by inflow)", "not above what the tree has there", F("F7 pressure the solve needs at the arterial roots (mmHg, weighted by inflow): mean"), 1)
row("pressure the arterial tree has there (mmHg; the node table's flows)", "-", F("F7 pressure the arterial tree has there (mmHg, weighted by inflow): mean"), 1)
row("needed less available (mmHg)", "0 or less", lambda r: r["flow"]["rows"]["F7 pressure the solve needs at the arterial roots (mmHg, weighted by inflow): mean"] - r["flow"]["rows"]["F7 pressure the arterial tree has there (mmHg, weighted by inflow): mean"], 1, upper=0.0, lower=-1e9)
row("the highest pressure needed at one root (mmHg)", "reported", F("F7 the same: highest"), 0)
row("F8 share of venous roots that give blood to the beds", "0; at most 0.01", F("F8 share of venous roots that give blood to the beds"), 3, upper=0.01, lower=0.0)
row("arterial roots of the solve per mm2 of what is saved", "-", F("arterial roots per mm2 of what is saved"), 1)
row("way of the blood from the drawn artery it leaves to the drawn vein it enters (mm, median)", "no measurement", lambda r: r["flow"]["ways"]["median_mm"], 2)
row("share of the pressure work in stems or branches (the judge's code)", "-", lambda r: sum(v for k, v in own[r["name"]]["flow"]["mine"]["share of the pressure work by role"].items() if k in ("dissolving stem", "branch arteriole or venule")), 2)
row("share of the pressure work in capillaries", "-", lambda r: own[r["name"]]["flow"]["mine"]["share of the pressure work by role"]["capillary"], 2)

(J / "out" / "summary.md").write_text("\n".join(lines) + "\n")
(J / "out" / "summary.json").write_text(json.dumps(data, indent=1, default=str) + "\n")
print("\n".join(lines))
