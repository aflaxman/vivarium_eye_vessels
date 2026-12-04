"""The cases under one or more policies of joins: what was made live and how its blood runs. python caseflow_table.py DIR TAG [TAG ...]"""
import json, sys, glob, os
folder, tags = sys.argv[1], sys.argv[2:]
for tag in tags:
    print(f"\n**{tag}**\n")
    print("| eye, case | joins made (by kind) | made live: mm (by bed) | taken out as wider than 0.5 mm | group in the box of the case: mm; mean speed mm/s; quartiles; share below a tenth of its bed's mean | its bed in what is saved: mean mm/s | other vessels in its box: intermediate mm/s (share below a tenth); deep | judge B, field proper: on no way |")
    print("|---|---|---|---|---|---|---|---|")
    for p in sorted(glob.glob(f"{folder}/{tag}_e*.look.json")):
        name = os.path.basename(p)[len(tag) + 1 : -len(".look.json")]
        rec = json.load(open(p.replace(".look.json", ".json")))
        w = rec["wiring"]
        groups = json.load(open(p))
        j = rec.get("judge", {}).get("both_sides", {})
        cells = []
        for g in sorted(groups, key=lambda g: -g["mm"]):
            if g["mm"] < 0.05:
                continue
            o = g.get("other_vessels_in_its_box", {})
            cells.append((f"{g['mm']}; {g.get('mean_speed')}; {g.get('quartiles')}; {g.get('share_of_it_below_a_tenth_of_its_bed')}", f"{g.get('mean_speed_of_the_bed_in_what_is_saved', {}).get('1')}",
                          "; ".join(f"{o[k]['mean_speed']} ({o[k]['share_below_a_tenth_of_the_bed']})" if k in o else "-" for k in ("2", "3"))))
        print(f"| {name} | {w['joins']['made']} {w['joins'].get('by_kind')} | {round(w['made_live_by_a_join']['mm'], 2)} {w['made_live_by_a_join']['by_bed']} | {round(w['of_these_on_a_branch_wider_than_the_reach']['mm'], 2)} | " + " // ".join(c[0] for c in cells) + " | " + (cells[0][1] if cells else "-") + " | " + " // ".join(c[2] for c in cells) + f" | {j.get('on_no_way_from_an_artery_to_a_vein')} |")
