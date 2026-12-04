"""collect_extra.py: the rules of the pattern and the amount as measured on the second freeze, from the result files of the judges'
code (work/m/fin*, work/m/expect) and the build records. Writes work/m/extra.json and prints a short account of each part.

    python collect_extra.py"""
import glob
import json
import os
from pathlib import Path

import numpy as np

B = Path(__file__).resolve().parent.parent
M = B / "work" / "m"
W = B / "work" / "nets"
EYES = (6001, 6002, 6003, 6004, 6005, 6006, 6007, 6008)


def load(path):
    try:
        return json.loads(Path(path).read_text())
    except Exception:  # noqa: BLE001
        return None


def get(d, *keys):
    for k in keys:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def wiring_row(w):
    if w is None:
        return None
    e, b = w["ends_and_islands"], w["both_sides"]
    parts = b["parts_of_the_graph_of_vessels_not_drawn"]
    pairs = w["crossings_without_a_junction"]["pairs"]
    return dict(blind_ends=e["blind_ends_of_vessels_not_drawn_in_the_field_proper"], bare_tips=e["tips_of_drawn_vessels_with_nothing_at_the_tip_in_the_field_proper"],
                islands=e["islands (parts without a drawn vessel)"]["certain (no cut end)"], on_no_way=b["on_no_way_from_an_artery_to_a_vein"], on_no_way_mm=round(b["their_length_mm"], 3),
                by_bed_mm={k: round(v, 3) for k, v in b["by_bed_mm"].items() if v}, one_sided_parts=sum(parts[k]["parts"] for k in parts if "certain" in k and parts[k]["length_mm_in_the_field_proper"] > 0),
                one_sided_parts_with_nothing_in_the_field_proper=sum(parts[k]["parts"] for k in parts if "certain" in k and parts[k]["length_mm_in_the_field_proper"] == 0),
                bed_with_itself_at_one_depth=pairs.get("nerve fibre bed x nerve fibre bed", {}).get("at_one_depth", 0),
                bed_with_another_at_one_depth=sum(v.get("at_one_depth", 0) for k, v in pairs.items() if k.startswith("nerve fibre bed x") and k != "nerve fibre bed x nerve fibre bed"))


def saved_row(s):
    if s is None:
        return None
    r = s["what is saved less a rim of 50 um"]
    return dict(blind_ends=r["ends_and_islands"]["blind_ends_of_vessels_not_drawn_in_what_is_saved"], islands=r["ends_and_islands"]["islands (parts without a drawn vessel)"]["certain (no cut end)"],
                on_no_way=r["both_sides"]["on_no_way_from_an_artery_to_a_vein"], on_no_way_mm=round(r["both_sides"]["their_length_mm"], 3), by_bed_mm={k: round(v, 3) for k, v in r["both_sides"]["by_bed_mm"].items() if v})


def same_row(d):
    if d is None:
        return None
    out = dict(region=d["region"], pieces=d["a_in_b"]["pieces"])
    for way in ("a_in_b", "b_in_a"):
        w = d[way]
        out[way] = dict(without_the_same_piece=w["without_the_same_piece"], another_lumen=w["with_another_lumen"], another_kind_bed_or_role=w["with_another_kind_bed_or_role"],
                        by_bed={k: [v["without"], v["another_lumen"]] for k, v in w["by_bed (pieces that are not drawn)"].items() if v["without"] or v["another_lumen"]})
    out["same"] = all(out[w]["without_the_same_piece"] == 0 and out[w]["another_lumen"] == 0 and out[w]["another_kind_bed_or_role"] == 0 for w in ("a_in_b", "b_in_a"))
    return out


def other_row(d):
    """jm_other.py: groups of pieces that differ, the nerve fibre bed and the links apart from the other beds."""
    if d is None:
        return None
    text = json.dumps(d)
    out = {}
    for key in ("the other beds", "other beds", "the nerve fibre bed", "links", "summary"):
        if key in d:
            out[key] = d[key]
    return out or dict(keys=list(d.keys())[:12], size=len(text))


out = {}
# ---- the fourteen delivered networks and the twelve 6 mm fields: judge B's wiring rows
nets = sorted(os.path.basename(p)[: -len(".build.json")] for p in glob.glob(str(B / "networks" / "*.build.json")))
out["delivered"] = {n: dict(field_proper=wiring_row(load(M / "fin" / f"wiring_{n}.json")), saved_less_50um=saved_row(load(M / "fin" / f"saved_{n}.json"))) for n in nets}
six = {}
for e in (6001, 6002, 6003, 6004, 6005, 6006, 6007, 6008, 6101, 6102, 6701, 6702):
    tag = "fin" if e in (6001, 6005) else "fin_six"
    rec = load((B / "networks" if e in (6001, 6005) else W / "fin_six") / f"eye{e}_6mm_fovea.json")
    check = get(rec, "growth", "nfl", "check_of_ways")
    six[e] = dict(field_proper=wiring_row(load(M / tag / f"wiring_eye{e}_6mm_fovea.json")), saved_less_50um=saved_row(load(M / tag / f"saved_eye{e}_6mm_fovea.json")), check_of_ways=check)
out["twelve_6mm_fields"] = six
print("DELIVERED, field proper [blind ends, islands, on no way, one-sided parts, bed x bed at one depth] | bare tips:")
for n, v in out["delivered"].items():
    f = v["field_proper"]
    if f:
        print(f"  {n:22s} {[f['blind_ends'], f['islands'], f['on_no_way'], f['one_sided_parts'], f['bed_with_itself_at_one_depth']]} | {f['bare_tips']} | saved less 50 um: {v['saved_less_50um'] and [v['saved_less_50um']['on_no_way'], v['saved_less_50um']['by_bed_mm']]}")
print("TWELVE 6 mm FIELDS, field proper [blind ends, islands, on no way (mm, by bed), one-sided parts] | saved less 50 um:")
for e, v in six.items():
    f = v["field_proper"]
    if f:
        print(f"  eye {e}: {[f['blind_ends'], f['islands'], f['on_no_way'], f['on_no_way_mm'], f['by_bed_mm'], f['one_sided_parts']]} | {v['saved_less_50um'] and [v['saved_less_50um']['islands'], v['saved_less_50um']['on_no_way'], v['saved_less_50um']['by_bed_mm']]}")
# ---- other fields of the tests: on and across the head, dense
out["other_fields"] = {os.path.basename(p)[len("wiring_"):-5]: wiring_row(load(p)) for tag in ("fin_head", "fin_halo") for p in sorted(glob.glob(str(M / tag / "wiring_*.json")))}
for n, f in out["other_fields"].items():
    print(f"  {n:26s} {[f['blind_ends'], f['islands'], f['on_no_way'], f['one_sided_parts']]} bare tips {f['bare_tips']}")
# ---- bytes
bytes_txt = (M / "fin" / "bytes.txt").read_text().strip().splitlines() if (M / "fin" / "bytes.txt").exists() else []
out["bytes"] = dict(last_line=bytes_txt[-1] if bytes_txt else None, lines=bytes_txt)
print("BYTES:", out["bytes"]["last_line"])
# ---- the same tissue; halos
same, halo = {}, {}
for p in sorted(glob.glob(str(M / "fin" / "same_*.json"))):
    name = os.path.basename(p)[len("same_"):-5]
    (halo if name.startswith("halo_") else same)[name] = same_row(load(p))
out["same_tissue"], out["halos_same_tissue"] = same, halo
print("SAME TISSUE:", sum(1 for v in same.values() if v and v["same"]), "of", len(same), "comparisons the same;", sum(v["pieces"] for v in same.values() if v), "pieces")
for n, v in same.items():
    if v and not v["same"]:
        print("   NOT the same:", n, v["a_in_b"], v["b_in_a"])
print("HALOS (judge B's same_tissue):", sum(1 for v in halo.values() if v and v["same"]), "of", len(halo), "the same")
for n, v in halo.items():
    if v and not v["same"]:
        print("   differs:", n, v["region"], v["a_in_b"]["by_bed"], v["b_in_a"]["by_bed"], "| pieces without:", v["a_in_b"]["without_the_same_piece"], v["b_in_a"]["without_the_same_piece"])
out["halos_exact_pieces"] = {os.path.basename(p)[len("other_"):-5]: load(p) for p in sorted(glob.glob(str(M / "fin" / "other_halo_*.json")))}
out["without_the_bed"] = {os.path.basename(p)[len("other_nobed_"):-5]: load(p) for p in sorted(glob.glob(str(M / "fin" / "other_nobed_*.json")))}
# ---- cost
cost = {}
for n in nets:
    d = load(B / "networks" / f"{n}.build.json")
    cost[n] = dict(seconds=d["seconds_make"], seconds_of_the_bed=d["seconds_nfl"], peak_memory_mb=d["peak_memory_mb"])
out["cost"] = cost
for kind in ("3mm_fovea", "4p5mm_disc", "6mm_fovea"):
    v = [c for n, c in cost.items() if n.endswith(kind)]
    if v:
        print(f"COST {kind}: {min(c['seconds'] for c in v):.1f} to {max(c['seconds'] for c in v):.1f} s (the bed {min(c['seconds_of_the_bed'] for c in v):.1f} to {max(c['seconds_of_the_bed'] for c in v):.1f} s), peak {min(c['peak_memory_mb'] for c in v):.0f} to {max(c['peak_memory_mb'] for c in v):.0f} MB")
# ---- the amount: step by step, in what is saved
amount = {}
for n in nets:
    d = load(B / "networks" / f"{n}.json")
    g = get(d, "growth", "nfl") or {}
    s = g.get("length_in_what_is_saved_step_by_step", {})
    amount[n] = dict(steps=s, ears=dict(share_on_no_ear=get(g, "ears", "share_of_the_bed_on_no_ear_in_what_is_saved"), head=get(g, "ears", "on_the_nerve_head")), head=get(g, "nerve_head", "length_step_by_step"),
                     links=g.get("links"), joins={k: v for k, v in (g.get("joins") or {}).items() if not isinstance(v, dict)}, tips=g.get("tips"), walls=g.get("walls"), check_of_ways=g.get("check_of_ways"),
                     left_standing=get(g, "ears", "pieces_left_standing_by_the_other_beds"), brought_onto_an_ear=get(g, "ears", "of_these_brought_onto_an_ear"))
out["amount_step_by_step"] = amount
print("AMOUNT, 3 mm fields: made over asked, share the walls take of what is traced, share on no ear:")
for n in nets:
    s = amount[n]["steps"]
    if n.endswith("3mm_fovea") and s:
        keys = list(s.keys())
        traced, clear = s.get("capillaries_as_traced_where_the_sheet_is_mm"), s.get("capillaries_clear_of_drawn_walls_mm")
        print(f"  {n}: made/asked {s.get('bed_made_over_asked')} | walls take {None if not traced else round(1 - clear / traced, 3)} | on no ear {amount[n]['ears']['share_on_no_ear'] and round(amount[n]['ears']['share_on_no_ear'], 3)} | keys {keys if n.startswith('eye6001') else ''}")
print("HEAD (disc fields): on no ear; bed on the head over asked; ties; tips:")
for n in nets:
    if n.endswith("disc"):
        a = amount[n]
        print(f"  {n}: on no ear {a['ears']['head'] and round(a['ears']['head']['share_on_no_ear'], 3)} | {a['head']} | tips {a['tips']}")
# ---- probes of the walls
probes = {}
for tag in ("p2_walls12", "p2_walls15"):
    for e in (6001, 6002, 6005):
        d = load(W / tag / f"eye{e}_3mm_fovea.json")
        s = get(d, "growth", "nfl", "length_in_what_is_saved_step_by_step")
        probes.setdefault(tag, {})[e] = s
        base = amount.get(f"eye{e}_3mm_fovea", {}).get("steps", {})
        if s:
            print(f"PROBE {tag} eye {e}: made/asked {s.get('bed_made_over_asked')} (as delivered {base.get('bed_made_over_asked')}); capillaries on ears {s.get('capillaries_on_ears_mm')} mm ({base.get('capillaries_on_ears_mm')})")
out["probes_walls"] = probes
out["expect_prototype"] = load(M / "expect" / "prototype.json")
out["expect_package_summary"] = get(load(M / "expect" / "package.json"), "summary")
(M / "extra.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
print("wrote", M / "extra.json")
