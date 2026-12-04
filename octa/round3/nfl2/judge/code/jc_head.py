"""Collect the rows of the nerve head: eyes 6001 to 6004 (delivered bytes) and 6801 to 6804 (nobody had built there).
    python jc_head.py OUT.json"""
import json, sys
from pathlib import Path
J = Path(__file__).resolve().parent.parent
W = J / "work"
def load(p):
    return json.loads(p.read_text()) if p.exists() else None
out = {}
for e in (6001, 6002, 6003, 6004, 6801, 6802, 6803, 6804):
    n = f"{e}_disc45"
    h, w, o, th, ti, tp = load(W / "head" / f"{n}.json"), load(W / "w" / f"{n}.json"), load(W / "own" / f"{n}.json"), load(W / "through" / f"{n}.json"), load(W / "ties" / f"{n}.json"), load(W / "tips" / f"{n}.json")
    m = load(J / "nets" / "nfl2" / f"{n}.json")
    row = {}
    if h:
        b = h["bands"]
        row["bed_on_the_head_mm_per_mm2"] = b["on the head, 0.55 to 1.0 disc radii"]["bed_mm_per_mm2"]
        row["rule_2_2_on_the_head"] = b["on the head, 0.55 to 1.0 disc radii"]["rule_2_2_mm_per_mm2"]
        row["over_the_rule"] = {k: v["bed_mm_per_mm2"] / v["rule_2_2_mm_per_mm2"] for k, v in b.items()}
        row["spacing_um_all_round"] = [v["all round"] for v in h["spacing_um"].values()]
        row["spacing_um_by_sector_least_most"] = [min(min(v["by sector of 60 degrees (from -180 degrees)"]) for v in h["spacing_um"].values()), max(max(v["by sector of 60 degrees (from -180 degrees)"]) for v in h["spacing_um"].values())]
    if m:
        nf = m["growth"]["nfl"]
        row["share_of_the_bed_on_the_head_not_made"] = nf["ears"]["on_the_nerve_head"]["share_on_no_ear"]
        row["bed_on_the_head_before_the_ears_mm"] = nf["ears"]["on_the_nerve_head"]["bed_before_the_ears_mm"]
        nh = nf["nerve_head"]
        row["record"] = {k: nh.get(k) for k in ("places_on_the_head", "ties", "feeding", "ends_without_a_root", "parts_on_the_head_with_a_feeding_and_a_draining_tie", "parts_on_the_head_with_two_ties_of_one_kind")}
        row["record"]["ties_made"] = nf["ears"]["ties_made"]
        row["record"]["length_step_by_step"] = nh.get("length_step_by_step")
        row["record"]["tips"] = nf["tips"]
        row["made_over_asked_in_what_is_saved"] = nf["length_in_what_is_saved_step_by_step"]["bed_made_over_asked"]
        row["check_of_ways"] = {k: nf["check_of_ways"][k] for k in ("pieces_of_the_bed_on_no_way", "pieces_of_links_and_ties_on_no_way", "still_on_no_way_in_what_is_saved")}
    if w:
        e_, b_ = w["ends_and_islands"], w["both_sides"]
        row["B"] = dict(bare_tips=e_["tips_of_drawn_vessels_with_nothing_at_the_tip_in_the_field_proper"], stub_mm=e_.get("drawn_vessel_beyond_its_last_junction_mm (sum over those tips)"), longest_stub_um=e_.get("longest_such_stub_um"),
                        blind_ends=e_["blind_ends_of_vessels_not_drawn_in_the_field_proper"], islands=e_["islands (parts without a drawn vessel)"]["certain (no cut end)"], on_no_way=b_["on_no_way_from_an_artery_to_a_vein"], on_no_way_mm=b_["their_length_mm"],
                        crossings_at_one_depth_with_the_bed={k: v["at_one_depth"] for k, v in w["crossings_without_a_junction"]["pairs"].items() if "nerve fibre bed" in k and v["at_one_depth"]})
    if o:
        c = o["on no way, certain (a cut end counts as an artery and a vein)"]
        row["mine"] = dict(on_no_way_pieces_field=c["field proper"]["pieces"], on_no_way_pieces_saved_less_rim=c["saved less a rim of 50 um"]["pieces"], by_bed_saved_less_rim=c["saved less a rim of 50 um"]["by_bed_mm"], blind_ends=o["ends"]["field proper"]["blind_ends"], islands=o["islands"]["certain"])
    if th:
        ag = th["what"]["the nerve fibre bed"]["against"]
        row["bed_in_space"] = {k: dict(pieces=v["pieces"], deepest_um=v["deepest overlap (um)"]) for k, v in ag.items() if k in ("a drawn artery", "a drawn vein", "the superficial bed", "the intermediate or the deep bed", "a vessel between beds that is no link")}
        row["bed_in_space"]["beyond 20 um: pieces with any overlap"] = th["what"]["the nerve fibre bed"]["beyond 20 um: pieces with any overlap"]
        row["bed_in_space"]["beyond 20 um: one runs through the other"] = th["what"]["the nerve fibre bed"]["beyond 20 um: pieces that run through another lumen or have one run through them"]
    if ti:
        row["ties"] = {k: ti.get(k) for k in ("ties", "length_mm", "on_the_head", "arterial", "venous", "mean_length_um", "lumen_of_the_drawn_vessel_at_the_root_um", "share_of_ties_on_a_drawn_vessel_wider_than_um", "roots", "ties_per_root", "bed_on_the_head_mm", "ties_over_the_bed_on_the_head")}
    if tp:
        row["bare_tips_where"] = {k: tp[k] for k in ("bare_tips_in_the_field_proper", "inside_0_55_disc_radii", "between_0_55_and_1_0", "beyond_the_head", "wider_than_40_um")}
    out[e] = row
Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
f = lambda v, d=1: "-" if v is None else f"{v:.{d}f}"
print("| eye | bed on the head (rule) | over the rule: head; 0-0.25; 0.25-0.75; 0.75-1.25 mm beyond | not made on the head | spacing um (4 circles) | bare tips B (in the cup / on the ring) | on no way B / mine | pieces of the bed in a drawn lumen | ties: number; mm; over the bed on the head | ties on a drawn vessel wider than 30 / 60 / 100 um | largest star; roots with 3+ |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for e, r in out.items():
    if not r:
        continue
    ov = r.get("over_the_rule", {}); t = r.get("ties") or {}; bt = r.get("bare_tips_where") or {}; sp = r.get("bed_in_space") or {}
    print("|", e, "|", f(r.get("bed_on_the_head_mm_per_mm2")), "(" + f(r.get("rule_2_2_on_the_head")) + ")", "|", "; ".join(f(v, 2) for v in ov.values()), "|", f(100 * r["share_of_the_bed_on_the_head_not_made"]) + " %" if "share_of_the_bed_on_the_head_not_made" in r else "-", "|",
          ", ".join(f(v) for v in r.get("spacing_um_all_round", [])), "|", (r.get("B") or {}).get("bare_tips"), f"({bt.get('inside_0_55_disc_radii', '-')} / {bt.get('between_0_55_and_1_0', '-')})", "|",
          (r.get("B") or {}).get("on_no_way"), "/", (r.get("mine") or {}).get("on_no_way_pieces_field"), "|", (sp.get("a drawn artery") or {}).get("pieces", "-"), "+", (sp.get("a drawn vein") or {}).get("pieces", "-"), "|",
          t.get("ties", "-"), ";", f(t.get("length_mm")), ";", f(t.get("ties_over_the_bed_on_the_head"), 2), "|", " / ".join(f(v, 2) for v in (t.get("share_of_ties_on_a_drawn_vessel_wider_than_um") or {}).values()), "|",
          (t.get("ties_per_root") or {}).get("largest", "-"), ";", (t.get("ties_per_root") or {}).get("roots_with_3_or_more", "-"), "|")
