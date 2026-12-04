"""Task 4 in numbers: python summ.py BUILD_DIR [OUT.json]. Reads full/ (three fields and an odd one per eye, built with the mended copy), rules/
(copy against delivered, bytes, cost, halos, disc fields) and rows/ (the judge's rows) and prints compact tables."""

from __future__ import annotations

import glob
import json
import os
import sys
from pathlib import Path

import numpy as np

B = Path(sys.argv[1])
out: dict = {}


def load(path):
    try:
        return json.loads(Path(path).read_text())
    except Exception:
        return None


# ---------------------------------------------------------------- A4 and what was taken, per field
print("## The mended copy on the shaping eyes: rule A4, what goes, cost\n")
for name, label in (("f3", "3 mm at the fovea"), ("m4", "4 mm about (0.5, 0)"), ("f6", "6 mm at the fovea"), ("odd3", "3 mm about (0.137, -0.291)"), ("disc", "4.5 mm about the nerve head")):
    paths = sorted(glob.glob(str(B / "full" / f"e*_{name}.json"))) if name != "disc" else sorted(glob.glob(str(B / "rules" / "disc_e*.json")))
    recs = [r for r in (load(p) for p in paths) if r]
    if not recs:
        continue
    w = [r["wiring"] for r in recs]
    j = [r.get("judge", {}) for r in recs]
    bs = [q.get("both_sides", {}) for q in j]
    ei = [q.get("ends_and_islands", {}) for q in j]
    s50 = [q.get("both_sides_saved_less_50um", {}) for q in j]
    wide = [q["taken_out_of_what_is_saved_on_a_branch_wider_than_the_reach"] for q in w]
    row = dict(
        fields=len(recs),
        left_in_what_is_saved_fields=sum(1 for q in w if q["left_standing_on_no_way_in_what_is_saved"]["pieces"]),
        left_in_the_built_box_fields=sum(1 for q in w if q["left_standing_on_no_way_in_the_built_box"]["vessels"]),
        left_in_the_built_box_mm=round(sum(q["left_standing_on_no_way_in_the_built_box"]["mm"] for q in w), 2),
        judge_on_no_way_field_proper=dict(fields=sum(1 for q in bs if q.get("on_no_way_from_an_artery_to_a_vein")), vessels=sum(q.get("on_no_way_from_an_artery_to_a_vein", 0) for q in bs), mm=round(sum(q.get("their_length_mm", 0) for q in bs), 3)),
        judge_blind_ends_field=sum(q.get("blind_ends_of_vessels_not_drawn_in_the_field_proper", 0) for q in ei),
        judge_islands_certain=sum(q.get("islands (parts without a drawn vessel)", {}).get("certain (no cut end)", 0) for q in ei),
        judge_bare_tips_field=sum(q.get("tips_of_drawn_vessels_with_nothing_at_the_tip_in_the_field_proper", 0) for q in ei),
        judge_one_sided_parts=sum(sum(q.get("parts_of_the_graph_of_vessels_not_drawn", {}).get(k, {}).get("parts", 0) for k in ("arteries only, certain", "veins only, certain", "neither, certain")) for q in bs),
        judge_saved_less_50um=dict(fields=sum(1 for q in s50 if q.get("on_no_way_from_an_artery_to_a_vein")), vessels=sum(q.get("on_no_way_from_an_artery_to_a_vein", 0) for q in s50), mm=round(sum(q.get("their_length_mm", 0) for q in s50), 3)),
        taken_out_of_what_is_saved_share=[round(100 * q["share_of_the_length_not_drawn_in_what_is_saved"], 3) for q in w],
        wide_taken_saved=dict(fields=sum(1 for q in wide if q["pieces"]), mm=round(sum(q["mm"] for q in wide), 2), by_bed={k: round(sum(q["by_bed"].get(k, 0) for q in wide), 2) for k in sorted({k for q in wide for k in q["by_bed"]})},
                              per_field={f"{r['seed']}": round(q["mm"], 2) for r, q in zip(recs, wide) if q["pieces"]}),
        check_cut_0p3=dict(fields=sum(1 for q in w if q["what_is_saved_decided_otherwise_with_a_box_smaller_by_mm"]["0.3"]["pieces"]), pieces=sum(q["what_is_saved_decided_otherwise_with_a_box_smaller_by_mm"]["0.3"]["pieces"] for q in w)),
        tips_left_bare=sum(q.get("tips_left_bare", 0) for q in w), tips_tied=sum(q.get("tips_tied", 0) for q in w),
        seconds_build=dict(median=float(np.median([r["seconds_build"] for r in recs])), max=max(r["seconds_build"] for r in recs)),
        peak_mb_after_build=dict(median=float(np.median([r["peak_mb_after_build"] for r in recs])), max=max(r["peak_mb_after_build"] for r in recs)),
    )
    share = row.pop("taken_out_of_what_is_saved_share")
    row["taken_out_of_what_is_saved_percent"] = dict(mean=round(float(np.mean(share)), 3), least=min(share), most=max(share))
    fl = [r.get("flow", {}).get("field_proper", {}) for r in recs]
    row["still_share_by_bed (share of length below a tenth of the bed's mean speed, field proper; mean of the fields, least, most)"] = {
        b: [round(float(np.mean(v)), 4), round(min(v), 4), round(max(v), 4)] for b in ("superficial", "intermediate", "deep") for v in [[f[b]["share_of_length_below_a_tenth_of_the_mean"] for f in fl if b in f]] if v}
    row["mean_speed_by_bed_mm_s"] = {b: round(float(np.mean([f[b]["mean_speed_mm_s"] for f in fl if b in f])), 3) for b in ("superficial", "intermediate", "deep") if any(b in f for f in fl)}
    row["length_mm_in_the_field_proper_by_bed (mean of the fields)"] = {k: round(float(np.mean([r["length_mm_in_the_field_proper"][k] for r in recs])), 2) for k in ("1", "2", "3", "4")}
    out[name] = row
    print(f"**{label}**: " + json.dumps(row) + "\n")

# ---------------------------------------------------------------- A1
print("## A1: the same tissue (the judge's same_tissue.py)\n")
pairs = {}
for p in sorted(glob.glob(str(B / "full" / "e*_same_*.json"))):
    r = load(p)
    if not r:
        continue
    base = os.path.basename(p)
    eye = base.split("_")[0][1:]
    pair, region = base[len(f"e{eye}_same_") :].rsplit(".", 2)[0], base.rsplit(".", 2)[1]
    q = pairs.setdefault((pair, region), dict(eyes=0, pieces=0, without=0, other_lumen=0, other_label=0, worst=[]))
    q["eyes"] += 1
    for way in ("a_in_b", "b_in_a"):
        q["pieces"] += r[way].get("pieces", 0)
        lost = r[way].get("without_the_same_piece", 0) or 0
        q["without"] += lost
        q["other_lumen"] += r[way].get("with_another_lumen", 0) or 0
        q["other_label"] += r[way].get("with_another_kind_bed_or_role", 0) or 0
        if lost or r[way].get("with_another_lumen") or r[way].get("with_another_kind_bed_or_role"):
            q["worst"].append((eye, way, lost, r[way].get("with_another_lumen"), r[way].get("pieces_without_a_partner: um inside the edge of the region (least, median, 90 %, most)"), r[way].get("examples (x, y, bed, role, um inside)", [])[:2]))
for (pair, region), q in sorted(pairs.items()):
    print(f"- {pair} ({region}): {q['eyes']} eyes, {q['pieces']} pieces held against each other both ways, without the same piece {q['without']}, another lumen {q['other_lumen']}, another label {q['other_label']}" + (f"; where: {q['worst'][:6]}" if q["worst"] else ""))
out["same_tissue"] = {f"{k[0]} ({k[1]})": {kk: vv for kk, vv in v.items()} for k, v in pairs.items()}

# ---------------------------------------------------------------- the copy against the delivered prototype, bytes, cost, halos
print("\n## The copy with its two switches back against the delivered networks\n")
for p in sorted(glob.glob(str(B / "rules" / "delivered_*.txt"))):
    print("-", os.path.basename(p)[:-4], "|", " | ".join(Path(p).read_text().strip().splitlines()))
print("\n## A2: bytes from two processes\n")
for p in sorted(glob.glob(str(B / "rules" / "bytes_e*_??.txt")) + glob.glob(str(B / "rules" / "bytes_e*_f3.txt"))):
    print("-", os.path.basename(p)[:-4], "|", Path(p).read_text().strip().splitlines()[0][:160])
print("\n## A5: cost (seconds of the build, peak memory after it; each in a process of its own, in turn)\n")
cost = {}
for p in sorted(glob.glob(str(B / "rules" / "cost_e*.json"))):
    r = load(p)
    key = os.path.basename(p)[len("cost_") : -len(".json")].rsplit("_", 2)
    cost.setdefault(key[0], {}).setdefault(key[1], []).append((r["seconds_build"], r["peak_mb_after_build"]))
for field, d in cost.items():
    print("-", field, {k: v for k, v in d.items()})
out["cost"] = cost
print("\n## A3: the field built with another halo against the default build (1.0 mm), pieces of what the field saves that have no same piece (field proper in brackets)\n")
halos = {}
for p in sorted(glob.glob(str(B / "rules" / "halo_e*.saved.json"))):
    r, rf = load(p), load(p.replace(".saved.", ".field."))
    name = os.path.basename(p)[len("halo_") : -len(".saved.json")]
    field, halo = name.rsplit("_", 1)
    deep = [r[way].get("pieces_without_a_partner: um inside the edge of the region (least, median, 90 %, most)") for way in ("a_in_b", "b_in_a")]
    halos.setdefault(field, {})[halo] = dict(pieces=r["a_in_b"]["pieces"], without=[r["a_in_b"].get("without_the_same_piece"), r["b_in_a"].get("without_the_same_piece")], other_lumen=[r["a_in_b"].get("with_another_lumen"), r["b_in_a"].get("with_another_lumen")],
                                             field_without=[rf["a_in_b"].get("without_the_same_piece"), rf["b_in_a"].get("without_the_same_piece")] if rf else None, deepest_um_inside=[d[-1] if d else None for d in deep],
                                             by_bed={k: v["without"] for k, v in r["a_in_b"].get("by_bed (pieces that are not drawn)", {}).items() if v["without"]})
for field, d in halos.items():
    print("-", field, json.dumps(d))
out["halos"] = halos

# ---------------------------------------------------------------- the judge's rows
print("\n## The judge's rows on the 4 mm field: delivered (with round 1's bed 0) / without bed 0, old removal / mended\n")
rows = {}
for p in sorted(glob.glob(str(B / "rows" / "e*_*.json"))):
    if p.endswith(".build.json"):
        continue
    r = load(p)
    eye, v = os.path.basename(p)[1:-5].split("_")
    rows.setdefault(v, {})[eye] = r
out_rows = {}


def dig(d, *keys):
    for k in keys:
        if not isinstance(d, dict) or k not in d:
            return None
        d = d[k]
    return d


if rows:
    one = next(iter(next(iter(rows.values())).values()))
    print("parts:", list(one))
    for part in ("nasal", "basic"):
        if part in one:
            print(part, "keys:", json.dumps(one[part])[:1800])
if len(sys.argv) > 2:
    Path(sys.argv[2]).write_text(json.dumps(out, indent=1, default=str) + "\n")
