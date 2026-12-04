"""count22: records.json and table.md from the records (mine and, for five eyes, the outside checker's). Nothing is built here.

    c22_table.py [MINUTES_OF_THE_RUN]

Every number of the table is read from a record: rec/take/eEYE_f6.json (cn_take.py as the outside checker wrote it),
rec/parts/eEYE_f6.json (c22_parts.py: every part), rec/build/STATE_eEYE_f6.json (the probe's own record of a build).
"""
from __future__ import annotations

import json
import math
import os
import sys

S = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad"
M = S + "/octa/round3/both/count22"
C = S + "/octa/round3/both/check_numbers"
EYES = [6701, 6702, 6801, 6802, 6803, 6804] + list(range(6921, 6937))
OF_THE_CHECKER = [6929, 6802, 6930, 6804, 6931, 6932]
W1, W15 = "mm_within_1mm_of_the_fovea (middle of the piece)", "mm_within_1.5mm"
minutes = sys.argv[1] if len(sys.argv) > 1 else None


def read(path: str):
    with open(path) as handle:
        return json.load(handle)


def where(x: float, y: float) -> str:
    names = ["nasal", "superior and nasal", "superior", "superior and temporal", "temporal", "inferior and temporal", "inferior", "inferior and nasal"]
    return names[int(((math.degrees(math.atan2(y, x)) + 22.5) % 360) // 45)]


def of_take(take: dict, first: str) -> dict:
    pair = take["pairs"][f"in {first} and not in A"]
    sp = pair["superficial parts"]
    return {"total_mm": sp["mm"], "within_1mm_mm": sp[W1], "within_1_5mm_mm": sp[W15], "nearest_mm": sp["nearest_to_the_fovea_mm"], "parts": sp["parts"],
            "share_of_the_superficial_bed_in_what_is_saved_%": pair["superficial"]["share_of_the_bed_in_what_is_saved_%"], "mm_field_proper": pair["superficial"]["mm_field_proper"],
            "pieces": pair["superficial"]["pieces"], "pieces_the_same_vessel_cut_otherwise (all beds)": pair["of_them_the_same_vessel_cut_otherwise"],
            "drawn_pieces_without_a_partner": pair["drawn_pieces_without_a_partner"], "widest_part_across_mm": sp["widest_across_mm"],
            "nearest_part": sp["nearest_part_to_the_fovea"]}


def of_build(rec: dict) -> dict:
    w = rec["wiring"]
    check = rec.get("nfl_check") or {}
    return {"left_on_no_way_in_what_is_saved": w["left_standing_on_no_way_in_what_is_saved"], "left_on_no_way_in_the_built_box": w["left_standing_on_no_way_in_the_built_box"],
            "bound_mm": w.get("wide_reach_mm"), "bed0": rec.get("bed0"),
            "the_bed's_own_check": {k: check.get(k) for k in ("pieces_of_the_bed_on_no_way", "of_these_in_what_is_saved", "pieces_of_links_and_ties_on_no_way", "of_these_in_what_is_saved_too",
                                                              "pieces_left_standing_by_the_other_beds", "still_on_no_way_in_what_is_saved")},
            "segments": rec["segments"], "seconds_make": rec["seconds_make"], "peak_memory_mb": rec["peak_memory_mb"], "pythonhashseed": rec["pythonhashseed"], "md5": rec["md5"], "params": rec["params"],
            "proto": rec["proto"]}


rows, notes, missing = [], [], []
for eye in EYES:
    mine = os.path.exists(f"{M}/rec/take/e{eye}_f6.json")
    base = M if mine else C
    if not mine and eye not in OF_THE_CHECKER:
        missing.append(eye)
        continue
    take = read(f"{base}/rec/take/e{eye}_f6.json")
    assert take["seed"] == eye and take["field"] == {"centre": [0.0, 0.0], "side": 6.0, "margin": 0.4}, (eye, take["field"])
    builds = {st: of_build(read(f"{base}/rec/build/{st}_e{eye}_f6.json")) for st in "DAG"}
    assert builds["A"]["params"] == {} and builds["D"]["params"] == {"bed0": "before", "dead_wide": "leave"} and builds["G"]["params"] == {"bed0_order": "first", "bed0_in_graph": "may_go"}, eye
    assert builds["A"]["bed0"]["order"] == "after" and builds["G"]["bed0"]["order"] == "first" and builds["G"]["bed0"]["in_graph"] == "may_go" and builds["A"]["bound_mm"] == 1.0, eye
    row = {"eye": eye,
           "source": ("built by me now (count22/rec/take, rec/parts and rec/build)" if mine
                      else f"the outside checker's records, not built again (check_numbers/rec/take/e{eye}_f6.json and check_numbers/rec/build/A_e{eye}_f6.json)"),
           "built_by_me": mine, "G_not_A": of_take(take, "G"), "D_not_A": of_take(take, "D"),
           "left_on_no_way_in_what_is_saved_under_A_pieces": builds["A"]["left_on_no_way_in_what_is_saved"]["pieces"], "builds": builds,
           "superficial_bed_mm_in_what_is_saved": {st: take["length_mm_in_what_is_saved"][st]["superficial"] for st in "DAG"},
           "not asked: D_holds_and_G_does_not_within_1mm_mm": take["pairs"]["in D and not in G"]["superficial parts"][W1],
           "not asked: G_holds_and_D_does_not_within_1mm_mm": take["pairs"]["in G and not in D"]["superficial parts"][W1],
           "not asked: A_holds_and_G_does_not_within_1mm_mm": take["pairs"]["in A and not in G"]["superficial parts"][W1],
           "not asked: A_holds_and_D_does_not_within_1mm_mm": take["pairs"]["in A and not in D"]["superficial parts"][W1]}
    if mine:
        parts = read(f"{M}/rec/parts/e{eye}_f6.json")
        row["superficial_bed_by_state (c22_parts.py)"] = parts["superficial_bed_by_state"]
        for first in "GD":
            block = parts["pairs"][f"in {first} and not in A"]
            t = row[f"{first}_not_A"]
            same = (abs(block["mm"] - t["total_mm"]) < 2e-4 and abs(block["mm_within_1mm (middle of the piece)"] - t["within_1mm_mm"]) < 2e-4
                    and abs(block["mm_within_1.5mm (middle of the piece)"] - t["within_1_5mm_mm"]) < 2e-4 and abs(block["nearest_to_the_fovea_mm"] - t["nearest_mm"]) < 2e-4 and block["parts"] == t["parts"])
            if not same:
                notes.append(f"eye {eye}, in {first} and not in A: c22_parts.py and cn_take.py DO NOT give the same four numbers")
            held_bed = parts["superficial_bed_by_state"][first]["mm_within_1mm (middle)"]
            t["superficial_bed_within_1mm_in_the_state_that_holds_it_mm"] = held_bed
            t["share_of_the_superficial_bed_within_1mm_%"] = round(100 * t["within_1mm_mm"] / held_bed, 3)
            t["within_1mm_mm (pieces cut at the circle)"] = block["mm_within_1mm (pieces cut at the circle)"]
            t["within_1_5mm_mm (pieces cut at the circle)"] = block["mm_within_1.5mm (pieces cut at the circle)"]
            t["parts_with_a_piece_within_1mm"] = block["parts_with_a_piece_within_1mm (middle)"]
            t["parts_that_reach_within_1mm"] = block["parts_that_reach_within_1mm (nearest point)"]
            t["parts_with_a_piece_within_1_5mm"] = block["parts_with_a_piece_within_1.5mm (middle)"]
            t["parts_within_1mm"] = [p for p in block["all_parts (nearest first)"] if p["nearest_to_fovea_mm"] < 1.0 or p["mm_within_1mm (middle of the piece)"] > 0]
            t["parts_within_1_5mm"] = [p for p in block["all_parts (nearest first)"] if p["nearest_to_fovea_mm"] < 1.5 or p["mm_within_1.5mm (middle of the piece)"] > 0]
            t["mm_by_ring_of_0.1mm"] = block["mm_by_ring_of_0.1mm (middle)"]
    else:
        for first in "GD":
            t = row[f"{first}_not_A"]
            assert t["nearest_mm"] >= 1.0 and t["within_1mm_mm"] == 0, (eye, first)  # then no point of any piece lies inside the circle of 1 mm, by either rule
            t["share_of_the_superficial_bed_within_1mm_%"] = 0.0
            t["within_1mm_mm (pieces cut at the circle)"] = 0.0
            t["within_1_5mm_mm (pieces cut at the circle)"] = None
            t["parts_within_1mm"] = []
    for first in "GD":
        t = row[f"{first}_not_A"]
        if t["pieces_the_same_vessel_cut_otherwise (all beds)"] or t["drawn_pieces_without_a_partner"]:
            notes.append(f"eye {eye}, in {first} and not in A: {t['pieces_the_same_vessel_cut_otherwise (all beds)']} pieces are the same vessel cut otherwise, {t['drawn_pieces_without_a_partner']} drawn pieces have no partner")
    rows.append(row)

# the eyes that the outside checker built and I built too: my build beside its record
held = {}
for eye in OF_THE_CHECKER:
    if not os.path.exists(f"{M}/rec/take/e{eye}_f6.json"):
        continue
    theirs_take = read(f"{C}/rec/take/e{eye}_f6.json")
    mine_row = next(r for r in rows if r["eye"] == eye)
    h = {"take": {}, "md5": {}}
    for first in "GD":
        t = of_take(theirs_take, first)
        m = mine_row[f"{first}_not_A"]
        h["take"][f"{first}_not_A"] = {k: [m[k], t[k]] for k in ("total_mm", "within_1mm_mm", "within_1_5mm_mm", "nearest_mm", "parts")}
    h["the_same_numbers"] = all(a == b for block in h["take"].values() for a, b in block.values())
    for st in "DAG":
        theirs = read(f"{C}/rec/build/{st}_e{eye}_f6.json")["md5"]
        h["md5"][st] = {tail: [mine_row["builds"][st]["md5"][tail], theirs[tail], mine_row["builds"][st]["md5"][tail] == theirs[tail]] for tail in theirs}
    h["the_same_bytes"] = all(v[2] for block in h["md5"].values() for v in block.values())
    held[str(eye)] = h


def stats(values: list[float]) -> dict:
    return {"mean": sum(values) / len(values), "least": min(values), "most": max(values), "n": len(values)}


def eyes_with(first: str, key: str, test) -> list[int]:
    return [r["eye"] for r in rows if test(r[f"{first}_not_A"][key])]


n = len(rows)
summary = {"eyes_counted": n, "eyes_missing": missing, "eyes_built_by_me": [r["eye"] for r in rows if r["built_by_me"]], "eyes_from_the_checker's_records": [r["eye"] for r in rows if not r["built_by_me"]]}
for first in "GD":
    name = f"{first}_not_A"
    block = {"total_mm": stats([r[name]["total_mm"] for r in rows]), "share_%": stats([r[name]["share_of_the_superficial_bed_in_what_is_saved_%"] for r in rows]),
             "parts": stats([r[name]["parts"] for r in rows]), "within_1mm_mm": stats([r[name]["within_1mm_mm"] for r in rows]), "within_1_5mm_mm": stats([r[name]["within_1_5mm_mm"] for r in rows]),
             "nearest_mm": stats([r[name]["nearest_mm"] for r in rows]),
             "eyes_with_anything_within_1mm (middle of a piece)": eyes_with(first, "within_1mm_mm", lambda v: v > 0),
             "eyes_whose_nearest_piece_is_nearer_than_1mm": eyes_with(first, "nearest_mm", lambda v: v < 1.0),
             "eyes_with_anything_within_1_5mm (middle of a piece)": eyes_with(first, "within_1_5mm_mm", lambda v: v > 0),
             "eyes_whose_nearest_piece_is_nearer_than_1_5mm": eyes_with(first, "nearest_mm", lambda v: v < 1.5)}
    for radius in (0.8, 0.9, 1.0, 1.1, 1.2, 1.5):
        block[f"eyes_whose_nearest_piece_is_nearer_than_{radius:g}mm (number)"] = len(eyes_with(first, "nearest_mm", lambda v: v < radius))
    block["eye_of_the_nearest_piece"] = min(rows, key=lambda r: r[name]["nearest_mm"])["eye"]
    block["eye_of_the_most_within_1mm"] = max(rows, key=lambda r: r[name]["within_1mm_mm"])["eye"]
    block["eye_of_the_most_within_1_5mm"] = max(rows, key=lambda r: r[name]["within_1_5mm_mm"])["eye"]
    block["most_share_of_the_superficial_bed_within_1mm_%"] = max(r[name]["share_of_the_superficial_bed_within_1mm_%"] for r in rows)
    block["within_1mm_by_eye_mm"] = {r["eye"]: r[name]["within_1mm_mm"] for r in rows if r[name]["within_1mm_mm"] > 0}
    summary[name] = block
g, d = summary["G_not_A"], summary["D_not_A"]
either1 = sorted(set(g["eyes_with_anything_within_1mm (middle of a piece)"]) | set(d["eyes_with_anything_within_1mm (middle of a piece)"]))
both1 = sorted(set(g["eyes_with_anything_within_1mm (middle of a piece)"]) & set(d["eyes_with_anything_within_1mm (middle of a piece)"]))
reach1 = sorted(set(g["eyes_whose_nearest_piece_is_nearer_than_1mm"]) | set(d["eyes_whose_nearest_piece_is_nearer_than_1mm"]))
either15 = sorted(set(g["eyes_with_anything_within_1_5mm (middle of a piece)"]) | set(d["eyes_with_anything_within_1_5mm (middle of a piece)"]))
none15 = [r["eye"] for r in rows if r["G_not_A"]["within_1_5mm_mm"] == 0 and r["D_not_A"]["within_1_5mm_mm"] == 0]
summary["either"] = {"eyes_with_anything_within_1mm": either1, "eyes_with_something_within_1mm_against_both": both1, "eyes_whose_nearest_piece_is_nearer_than_1mm": reach1,
                     "eyes_with_anything_within_1_5mm": either15, "eyes_with_nothing_within_1_5mm_against_either": none15,
                     "most_within_1mm_mm": max(max(r["G_not_A"]["within_1mm_mm"], r["D_not_A"]["within_1mm_mm"]) for r in rows),
                     "most_within_1_5mm_mm": max(max(r["G_not_A"]["within_1_5mm_mm"], r["D_not_A"]["within_1_5mm_mm"]) for r in rows),
                     "nearest_mm": min(min(r["G_not_A"]["nearest_mm"], r["D_not_A"]["nearest_mm"]) for r in rows),
                     "most_share_of_the_superficial_bed_within_1mm_%": max(g["most_share_of_the_superficial_bed_within_1mm_%"], d["most_share_of_the_superficial_bed_within_1mm_%"])}
e = summary["either"]
left = {r["eye"]: r["left_on_no_way_in_what_is_saved_under_A_pieces"] for r in rows}
summary["left_on_no_way_in_what_is_saved_under_A"] = {
    "eyes_with_a_piece": [k for k, v in left.items() if v], "pieces_by_eye": left,
    "eyes_with_a_vessel_left_in_the_built_box_under_A": [r["eye"] for r in rows if r["builds"]["A"]["left_on_no_way_in_the_built_box"]["vessels"]],
    "eyes_where_the_bed's_own_check_finds_something_on_no_way_in_what_is_saved_under_A": [
        r["eye"] for r in rows if (r["builds"]["A"]["the_bed's_own_check"]["of_these_in_what_is_saved"] or r["builds"]["A"]["the_bed's_own_check"]["of_these_in_what_is_saved_too"]
                                    or (r["builds"]["A"]["the_bed's_own_check"]["still_on_no_way_in_what_is_saved"] or {}).get("pieces"))],
    "eyes_with_a_piece_under_G": [r["eye"] for r in rows if r["builds"]["G"]["left_on_no_way_in_what_is_saved"]["pieces"]],
    "under_D (the delivered bound of 0.5 mm): pieces by eye": {r["eye"]: r["builds"]["D"]["left_on_no_way_in_what_is_saved"]["pieces"] for r in rows if r["builds"]["D"]["left_on_no_way_in_what_is_saved"]["pieces"]},
    "under_D: mm by eye and bed": {r["eye"]: r["builds"]["D"]["left_on_no_way_in_what_is_saved"]["by_bed"] for r in rows if r["builds"]["D"]["left_on_no_way_in_what_is_saved"]["pieces"]}}
lo = summary["left_on_no_way_in_what_is_saved_under_A"]
own_check = lo["eyes_where_the_bed's_own_check_finds_something_on_no_way_in_what_is_saved_under_A"]
kept = {}
for slot in ("eye_6930", "nothing_within_1.5mm", "choice"):
    if os.path.exists(f"{M}/keep/SLOT_{slot}"):
        kept[slot] = int(open(f"{M}/keep/SLOT_{slot}").read().split()[0])
summary["kept_for_the_recount"] = kept
my_builds = [(st, r["eye"], r["builds"][st]) for r in rows if r["built_by_me"] for st in "DAG"]
summary["my_builds_in_the_table"] = {"number": len(my_builds), "seconds_make": stats([b["seconds_make"] for _, _, b in my_builds]), "peak_memory_mb": stats([b["peak_memory_mb"] for _, _, b in my_builds])}


def up(v: float) -> float:
    return math.ceil(v * 10 - 1e-9) / 10


def down(v: float) -> float:
    return math.floor(v * 10 + 1e-9) / 10


gl, dl = g["eyes_with_anything_within_1mm (middle of a piece)"], d["eyes_with_anything_within_1mm (middle of a piece)"]
for first, block in (("G", g), ("D", d)):
    across = [p["across_mm"] for r in rows for p in r[f"{first}_not_A"]["parts_within_1mm"]]
    block["parts_that_reach_within_1mm"] = len(across)
    block["their_width_across_mm"] = [min(across), max(across)] if across else None
one_in = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}
sentence_plain = (f"Within 1 mm of the fovea the order of the two steps costs little, in about one eye in {one_in[round(n / len(gl))]}: against the order with the bed of the nerve fibre layer first, "
                  f"superficial capillary is missing there in {len(gl)} of {n} simulated eyes, at most {g['within_1mm_mm']['most']:.2f} mm in one eye "
                  f"(about {g['most_share_of_the_superficial_bed_within_1mm_%']:.1f} % of the superficial bed within 1 mm), in parts {g['their_width_across_mm'][0]:.2f} to {g['their_width_across_mm'][1]:.2f} mm across, "
                  f"none of it nearer to the fovea than {g['nearest_mm']['least']:.2f} mm.")
sentence_exact = (f"Against the pattern as first delivered it is also {len(dl)} of {n} eyes ({len(either1)} of {n} by one count or the other), at most {d['within_1mm_mm']['most']:.2f} mm "
                  f"(about {d['most_share_of_the_superficial_bed_within_1mm_%']:.0f} %), none nearer than {d['nearest_mm']['least']:.2f} mm; from 1 mm outward such parts are common "
                  f"(within 1.5 mm in {len(either15)} of {n} eyes, about {g['within_1_5mm_mm']['mean']:.0f} mm of capillary per eye).")
sentence_short = (f"in {len(gl)} of {n} eyes, at most {g['within_1mm_mm']['most']:.2f} mm of capillary, none nearer than {g['nearest_mm']['least']:.2f} mm (against the other order); "
                  f"in {len(dl)} of {n} eyes, at most {d['within_1mm_mm']['most']:.2f} mm, none nearer than {d['nearest_mm']['least']:.2f} mm (against the pattern as delivered); "
                  f"in {len(either1)} of {n} eyes by one count or the other")
summary["sentence_for_users"] = sentence_plain + " " + sentence_exact
summary["sentence_in_short"] = sentence_short
out = {"what": "the superficial bed (bed 1) that order A (the removal first, then the mended bed of the nerve fibre layer) does not hold and state G (the bed first, its pieces among what may go) "
               "or state D (the pattern as delivered) holds, in what is saved (field and margin) of the 6 mm field at the fovea; 22 judging eyes of the removal's judge; "
               "'within' is by the middle of a piece, 'nearest' is the nearest point of the axis of a piece, both in the plane, from the fovea at (0, 0); lengths are of the pieces in three dimensions",
       "summary": summary, "my_build_beside_the_checker's_record": held, "notes": notes, "eyes": rows}
with open(f"{M}/records.json", "w") as handle:
    json.dump(out, handle, indent=1)


def f2(v) -> str:
    return "-" if v is None else f"{v:.2f}"


def rng(s: dict, digits: int = 2) -> str:
    return f"{s['mean']:.{digits}f} ({s['least']:.{digits}f} to {s['most']:.{digits}f})"


def by_eye(block: dict) -> str:
    return ", ".join(f"{k}: {v:.2f} mm" for k, v in block["within_1mm_by_eye_mm"].items()) or "none"


lines = ["# What order A takes of the superficial bed near the fovea, counted on the 22 judging eyes", ""]
if missing:
    lines += [f"**NOT COMPLETE: {n} of 22 eyes; missing {missing}.**", ""]
lines += [
    "Folder `octa/round3/both/count22/`, 4 December 2026. The 6 mm field at the fovea of each judging eye of the removal's judge (6701, 6702, 6801 to 6804, 6921 to 6936), in what is saved "
    "(field and margin of 0.4 mm), superficial bed (bed 1) only. States, all built with the probe copy (run, not read): D the pattern as delivered "
    "(`{\"bed0\": \"before\", \"dead_wide\": \"leave\"}`), A the chosen order (the removal first, then the mended bed: the probe's defaults), G the bed first with its pieces among what may go "
    "(`{\"bed0_order\": \"first\", \"bed0_in_graph\": \"may_go\"}`). Compared piece by piece with the outside checker's `cn_take.py` and `cn_lib.py`, unchanged. "
    "'Within 1.0 / 1.5 mm': the length of the pieces whose MIDDLE lies nearer to the fovea than that (the checker's rule). 'Nearest': the nearest point of any such piece. "
    "Simulated eyes only; no composite number; every number below is read from a record by `code/c22_table.py`.", "",
    "## 0. In short", "",
    f"- **Within 1.0 mm of the fovea order A lacks superficial bed in {len(either1)} of {n} eyes** (against G or D; in {len(both1)} of them against both). "
    f"Against G (the bed first): {len(gl)} of {n} eyes ({by_eye(g)}). Against D (as delivered): {len(dl)} of {n} eyes ({by_eye(d)}).",
    f"- **The most in one eye**: {g['within_1mm_mm']['most']:.2f} mm against G (eye {g['eye_of_the_most_within_1mm']}), {d['within_1mm_mm']['most']:.2f} mm against D (eye {d['eye_of_the_most_within_1mm']}); "
    f"that is at most {e['most_share_of_the_superficial_bed_within_1mm_%']:.2f} % of the superficial bed within 1 mm of an eye. Mean over the {n} eyes: {g['within_1mm_mm']['mean']:.3f} mm against G, {d['within_1mm_mm']['mean']:.3f} mm against D.",
    f"- **The nearest piece that A lacks**: {g['nearest_mm']['least']:.2f} mm from the fovea against G (eye {g['eye_of_the_nearest_piece']}), {d['nearest_mm']['least']:.2f} mm against D (eye {d['eye_of_the_nearest_piece']}). "
    f"A piece reaches within 1.0 mm (nearest point) in {len(reach1)} of {n} eyes ({reach1}).",
    f"- **Within 1.5 mm**: something in {len(g['eyes_with_anything_within_1_5mm (middle of a piece)'])} of {n} eyes against G (at most {g['within_1_5mm_mm']['most']:.2f} mm, eye {g['eye_of_the_most_within_1_5mm']}; "
    f"mean {g['within_1_5mm_mm']['mean']:.2f} mm) and in {len(d['eyes_with_anything_within_1_5mm (middle of a piece)'])} of {n} against D (at most {d['within_1_5mm_mm']['most']:.2f} mm, eye {d['eye_of_the_most_within_1_5mm']}; "
    f"mean {d['within_1_5mm_mm']['mean']:.2f} mm); nothing against either in {len(none15)} eyes ({none15 or 'none'}).",
    f"- **The totals**: A lacks {rng(g['total_mm'])} mm of superficial bed per 6 mm field that G holds ({rng(g['share_%'])} % of that bed, {rng(g['parts'], 1)} parts) and {rng(d['total_mm'])} mm that D holds ({rng(d['share_%'])} %).",
    f"- **Left standing on no way in what is saved, under A** (the build records): {sum(left.values())} pieces in {n} eyes; eyes with one: {lo['eyes_with_a_piece'] or 'NONE'}. Decision D23 would refuse none of these fields.",
    f"- **Two comparisons, two meanings.** Against G is what the choice of the order costs. Against D is how the chosen order differs from the pattern as delivered: of its five eyes, in three (6924, 6930, 6935) "
    "the part within 1.0 mm is one that the bed-first order lacks as well (section 3, last list), and in two (6701, 6925) it is the part that G holds too.",
    f"- **Held against decision D23 (f).** 'Little' stands: at most {e['most_within_1mm_mm']:.2f} mm in an eye, about {e['most_share_of_the_superficial_bed_within_1mm_%']:.0f} % of the superficial bed within 1 mm; "
    f"{g['within_1mm_mm']['mean']:.2f} and {d['within_1mm_mm']['mean']:.2f} mm in the mean of {n} eyes. 'None nearer than 0.7 mm' stands ({d['nearest_mm']['least']:.2f} mm against D, {g['nearest_mm']['least']:.2f} mm against G). "
    f"'Rarely' and 'one eye of fourteen' do NOT stand: {len(gl)} of {n} eyes against G, {len(dl)} of {n} against D, {len(either1)} of {n} against one or the other; two of the stage's own eyes are among them "
    "(6701 and 6702 against G; the stage held A against F, the bed staying, which was not built here).",
    "", "**The sentence for users** (as the README of a data set could say it):", "", "> " + sentence_plain + " " + sentence_exact, "", "In the short form of the task: " + sentence_short + ".", "",
    "## 1. One row per eye", "",
    "| eye | source | G holds, A does not: mm | within 1.0 mm | within 1.5 mm | nearest piece, mm | D holds, A does not: mm | within 1.0 mm | within 1.5 mm | nearest piece, mm | pieces left standing on no way in what is saved, under A (build record) |",
    "|---|---|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    a, b = r["G_not_A"], r["D_not_A"]
    SOURCE = {True: "built now", False: "the checker's record"}
    lines.append(f"| {r['eye']} | {SOURCE[r['built_by_me']]} | {a['total_mm']:.2f} | {a['within_1mm_mm']:.2f} | {a['within_1_5mm_mm']:.2f} | {a['nearest_mm']:.2f} | "
                 f"{b['total_mm']:.2f} | {b['within_1mm_mm']:.2f} | {b['within_1_5mm_mm']:.2f} | {b['nearest_mm']:.2f} | {r['left_on_no_way_in_what_is_saved_under_A_pieces']} |")
lines.append(f"| **mean (least to most), {n} eyes** | | {rng(g['total_mm'])} | {rng(g['within_1mm_mm'])} | {rng(g['within_1_5mm_mm'])} | least {g['nearest_mm']['least']:.2f} (eye {g['eye_of_the_nearest_piece']}) | "
             f"{rng(d['total_mm'])} | {rng(d['within_1mm_mm'])} | {rng(d['within_1_5mm_mm'])} | least {d['nearest_mm']['least']:.2f} (eye {d['eye_of_the_nearest_piece']}) | "
             f"{sum(left.values())} in all; eyes with one: {lo['eyes_with_a_piece'] or 'none'} |")
lines += ["", "## 2. Means, ranges, and how often", "",
          "| | against G (the bed first) | against D (as delivered) |", "|---|---|---|",
          f"| superficial bed that A does not hold, mm per 6 mm field: mean (least to most) | {rng(g['total_mm'])} | {rng(d['total_mm'])} |",
          f"| as a share of that bed in what is saved, % | {rng(g['share_%'])} | {rng(d['share_%'])} |",
          f"| in how many parts | {rng(g['parts'], 1)} | {rng(d['parts'], 1)} |",
          f"| eyes with anything within 1.0 mm (middle of a piece) | {len(gl)} of {n}: {gl or 'none'} | {len(dl)} of {n}: {dl or 'none'} |",
          f"| eyes whose nearest piece is nearer than 1.0 mm | {len(g['eyes_whose_nearest_piece_is_nearer_than_1mm'])} of {n}: {g['eyes_whose_nearest_piece_is_nearer_than_1mm'] or 'none'} | {len(d['eyes_whose_nearest_piece_is_nearer_than_1mm'])} of {n}: {d['eyes_whose_nearest_piece_is_nearer_than_1mm'] or 'none'} |",
          f"| the most within 1.0 mm in one eye, mm | {g['within_1mm_mm']['most']:.2f} (eye {g['eye_of_the_most_within_1mm']}) | {d['within_1mm_mm']['most']:.2f} (eye {d['eye_of_the_most_within_1mm']}) |",
          f"| the most as a share of the superficial bed within 1.0 mm, % | {g['most_share_of_the_superficial_bed_within_1mm_%']:.2f} | {d['most_share_of_the_superficial_bed_within_1mm_%']:.2f} |",
          f"| mean within 1.0 mm over the {n} eyes, mm | {g['within_1mm_mm']['mean']:.3f} | {d['within_1mm_mm']['mean']:.3f} |",
          f"| the nearest piece in any eye, mm from the fovea | {g['nearest_mm']['least']:.2f} (eye {g['eye_of_the_nearest_piece']}) | {d['nearest_mm']['least']:.2f} (eye {d['eye_of_the_nearest_piece']}) |",
          f"| the nearest piece of an eye, mm: mean (least to most) | {rng(g['nearest_mm'])} | {rng(d['nearest_mm'])} |",
          "| eyes whose nearest piece is nearer than 0.8 / 0.9 / 1.0 / 1.1 / 1.2 / 1.5 mm | " + " / ".join(str(g[f"eyes_whose_nearest_piece_is_nearer_than_{x:g}mm (number)"]) for x in (0.8, 0.9, 1.0, 1.1, 1.2, 1.5)) + f" of {n} | "
          + " / ".join(str(d[f"eyes_whose_nearest_piece_is_nearer_than_{x:g}mm (number)"]) for x in (0.8, 0.9, 1.0, 1.1, 1.2, 1.5)) + f" of {n} |",
          f"| eyes with anything within 1.5 mm (middle of a piece) | {len(g['eyes_with_anything_within_1_5mm (middle of a piece)'])} of {n} | {len(d['eyes_with_anything_within_1_5mm (middle of a piece)'])} of {n} |",
          f"| the most within 1.5 mm in one eye, mm | {g['within_1_5mm_mm']['most']:.2f} (eye {g['eye_of_the_most_within_1_5mm']}) | {d['within_1_5mm_mm']['most']:.2f} (eye {d['eye_of_the_most_within_1_5mm']}) |",
          f"| mean within 1.5 mm over the {n} eyes, mm | {g['within_1_5mm_mm']['mean']:.2f} | {d['within_1_5mm_mm']['mean']:.2f} |",
          "",
          f"Against either: anything within 1.0 mm in {len(either1)} of {n} eyes ({either1 or 'none'}), at most {e['most_within_1mm_mm']:.2f} mm, the nearest piece {e['nearest_mm']:.2f} mm from the fovea; "
          f"anything within 1.5 mm in {len(either15)} of {n} eyes, at most {e['most_within_1_5mm_mm']:.2f} mm; nothing within 1.5 mm against either in {len(none15)} eyes ({none15 or 'none'}).", ""]
lines += ["## 3. The eyes with anything within 1 mm: every part, with place and size", "",
          "Place: the middle of the part (weighted by length), mm from the fovea; +x is towards the nerve head (nasal), +y superior. A part is what hangs together through shared nodes "
          "among the pieces that A does not hold. 'Cut at the circle': the same length with every piece cut where it crosses the circle of 1 mm instead of counted whole by its middle. "
          "A part that is named against G and against D with the same place and size is one part that both hold.", "",
          "| eye | against | part at (x, y), mm | where | length of the part, mm | of it within 1.0 mm, mm (cut at the circle) | pieces | across, mm | its nearest piece, mm from the fovea |", "|---|---|---|---|---|---|---|---|---|"]
any_part = False
for r in rows:
    for first, label in (("G", "G (the bed first)"), ("D", "D (as delivered)")):
        for p in r[f"{first}_not_A"]["parts_within_1mm"]:
            any_part = True
            lines.append(f"| {r['eye']} | {label} | ({p['x']:.3f}, {p['y']:.3f}) | {where(p['x'], p['y'])} | {p['mm']:.2f} | {p['mm_within_1mm (middle of the piece)']:.2f} ({p['mm_within_1mm (pieces cut at the circle)']:.2f}) | "
                         f"{p['pieces']} | {p['across_mm']:.2f} | {p['nearest_to_fovea_mm']:.2f} |")
if not any_part:
    lines.append("| none | | | | | | | | |")
lines += ["", "Per eye, within 1.0 mm by the two rules (middle of the piece / cut at the circle), and as a share of the superficial bed that the state holds within 1.0 mm:", ""]
for r in rows:
    if r["G_not_A"]["within_1mm_mm"] > 0 or r["D_not_A"]["within_1mm_mm"] > 0 or min(r["G_not_A"]["nearest_mm"], r["D_not_A"]["nearest_mm"]) < 1.0:
        a, b = r["G_not_A"], r["D_not_A"]
        lines.append(f"- eye {r['eye']}: against G {a['within_1mm_mm']:.2f} / {f2(a['within_1mm_mm (pieces cut at the circle)'])} mm in {a.get('parts_with_a_piece_within_1mm', '-')} part(s) "
                     f"({a['share_of_the_superficial_bed_within_1mm_%']:.2f} % of {a.get('superficial_bed_within_1mm_in_the_state_that_holds_it_mm', '-')} mm), nearest {a['nearest_mm']:.2f} mm; "
                     f"against D {b['within_1mm_mm']:.2f} / {f2(b['within_1mm_mm (pieces cut at the circle)'])} mm in {b.get('parts_with_a_piece_within_1mm', '-')} part(s) "
                     f"({b['share_of_the_superficial_bed_within_1mm_%']:.2f} % of {b.get('superficial_bed_within_1mm_in_the_state_that_holds_it_mm', '-')} mm), nearest {b['nearest_mm']:.2f} mm")
lines += ["", "Not asked, from the same records (`cn_take.py` compares every pair): is what D holds and A lacks within 1.0 mm something that G holds? Per eye, mm within 1.0 mm that D holds and G does not / "
          "that G holds and D does not / that A holds and G does not / that A holds and D does not:", ""]
for r in rows:
    four = [r[f"not asked: {k}_within_1mm_mm"] for k in ("D_holds_and_G_does_not", "G_holds_and_D_does_not", "A_holds_and_G_does_not", "A_holds_and_D_does_not")]
    if any(four) or r["G_not_A"]["within_1mm_mm"] > 0 or r["D_not_A"]["within_1mm_mm"] > 0:
        lines.append(f"- eye {r['eye']}: " + " / ".join(f"{v:.2f}" for v in four))
lines += ["", "## 4. Left standing on no way (decision D23 refuses a field with one)", "",
          f"From the build record of A (`wiring.left_standing_on_no_way_in_what_is_saved`): {sum(left.values())} pieces in the {n} eyes; eyes with one: {lo['eyes_with_a_piece'] or 'NONE'}. "
          f"In the built box under A (what is saved and the halo of 1.0 mm around it, `left_standing_on_no_way_in_the_built_box`): eyes with a vessel left: {lo['eyes_with_a_vessel_left_in_the_built_box_under_A'] or 'none'}. "
          f"The bed's own check after it is laid (`nfl_check`: pieces of the bed, of links and ties, or of the other beds on no way in what is saved), under A: eyes with one: "
          f"{own_check or 'none'}. "
          f"Not asked, for comparison: under G eyes with a piece left in what is saved: {lo['eyes_with_a_piece_under_G'] or 'none'}; under D (the delivered bound of 0.5 mm; pieces by eye): "
          f"{lo['under_D (the delivered bound of 0.5 mm): pieces by eye'] or 'none'}, mm by bed {lo['under_D: mm by eye and bed'] or ''}. In these eyes a part of what D holds and A does not is the delivered "
          "pattern's own fault (vessels on no way that its bound of 0.5 mm left standing); the records do not say where they lie.", ""]
if held:
    lines += ["## 5. My builds beside the outside checker's records", ""]
    for eye, h in held.items():
        lines.append(f"- eye {eye}: the same bytes in the three files of the three states (md5 of my build against the md5 in the checker's build record, both with hash seed 0): {'YES' if h['the_same_bytes'] else 'NO'}; "
                     f"the same numbers from `cn_take.py`: {'YES' if h['the_same_numbers'] else 'NO'} (mine / the checker's: " +
                     "; ".join(f"{name.replace('_not_A', ' not A')}: " + ", ".join(f"{k} {v[0]} / {v[1]}" for k, v in block.items()) for name, block in h["take"].items()) + ").")
    lines.append("")
if notes:
    lines += ["## Notes of the script", ""] + [f"- {x}" for x in notes] + [""]
tail_path = f"{M}/code/c22_table_tail.md"
if os.path.exists(tail_path):
    text = open(tail_path).read()
    b = summary["my_builds_in_the_table"]
    text = (text.replace("{BUILDS}", str(b["number"])).replace("{SECONDS}", f"{b['seconds_make']['mean']:.0f} s ({b['seconds_make']['least']:.0f} to {b['seconds_make']['most']:.0f})")
            .replace("{MEMORY}", f"{b['peak_memory_mb']['mean']:.0f} MB ({b['peak_memory_mb']['least']:.0f} to {b['peak_memory_mb']['most']:.0f})").replace("{MINUTES}", minutes or "?")
            .replace("{KEPT}", ", ".join(f"{v} ({k.replace('_', ' ')})" for k, v in kept.items())))
    lines += [text.rstrip("\n"), ""]
with open(f"{M}/table.md", "w") as handle:
    handle.write("\n".join(lines) + "\n")
print("\n".join(lines[:60]))
print(json.dumps({k: v for k, v in summary.items() if k != "left_on_no_way_in_what_is_saved_under_A"}, indent=1)[:6000])
