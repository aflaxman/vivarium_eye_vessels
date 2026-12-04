"""My recount of three eyes beside the colleague's records, and the summary recomputed from the
22 records and from the 22 rows of the table.  Reads json and markdown only.

usage: beside.py RECOUNT.json RECORDS.json TABLE.md
"""
import json
import re
import sys

mine = json.load(open(sys.argv[1]))
rec = json.load(open(sys.argv[2]))
table = open(sys.argv[3]).read().splitlines()
eyes = {e["eye"]: e for e in rec["eyes"]}

print("=== 1. the three eyes: mine / the colleague's ===")
MAIN = "main (bed 1, no partner among all pieces, ends x y depth)"
worst = 0.0
for eye in sorted(mine, key=int):
    m = mine[eye]
    c = eyes[int(eye)]
    print(f"eye {eye}  fovea {m['fovea_read_from_the_description']}")
    for s in "DAG":
        st = m["states"][s]
        print("   state", s, "bed0", st["bed0"], "wiring", st["wiring"])
    for s in "DAG":
        b = m["bed"][s]
        cb = c["superficial_bed_mm_in_what_is_saved"][s]
        print(
            f"   bed 1 of {s}: mine {b['bed1_mm']:.3f} mm (capillaries only {b['bed1_mm_capillaries_only']:.3f})"
            f" / colleague {cb}; within 1 mm mine {b['bed1_mm_within_1mm']:.3f}; kinds {b['bed1_pieces_by_kind']};"
            f" twice-held ends {b['bed1_pieces_with_the_ends_of_another_piece']}; no length {b['bed1_pieces_of_no_length']};"
            f" farthest middle {b['largest_distance_of_a_middle_from_the_field_centre_along_an_axis_mm']:.4f}"
        )
    for key in ("G_not_A", "D_not_A"):
        t = m[key][MAIN]
        cc = c[key]
        pairs = [
            ("total_mm", t["total_mm"], cc["total_mm"]),
            ("within_1mm_mm", t["within_1mm_mm"], cc["within_1mm_mm"]),
            ("within_1_5mm_mm", t["within_1_5mm_mm"], cc["within_1_5mm_mm"]),
            ("nearest_mm", t["nearest_point_mm"], cc["nearest_mm"]),
            ("pieces", t["pieces"], cc["pieces"]),
            ("parts", m[key]["parts"], cc["parts"]),
            ("cut at 1.0", t["within_1mm_mm_cut_at_the_circle"], cc.get("within_1mm_mm (pieces cut at the circle)")),
            ("cut at 1.5", t["within_1_5mm_mm_cut_at_the_circle"], cc.get("within_1_5mm_mm (pieces cut at the circle)")),
        ]
        print(f"   {key}:")
        for name, a, b in pairs:
            d = None if b is None else abs(a - b)
            if d is not None and name not in ("pieces", "parts"):
                worst = max(worst, d)
            print(f"      {name:16s} mine {a:.4f}  colleague {b}  difference {d if d is None else round(d, 5)}")
        print("      in the plane total", round(t["total_mm_in_the_plane"], 4), "nearest middle", round(t["nearest_middle_mm"], 4),
              "kinds", t["by_kind_pieces"], "roles", t["by_role_pieces"])
        for v in ("variant: partner must be of bed 1", "variant: ends matched in x and y only", "variant: capillaries of bed 1 only (kind 3)"):
            w = m[key][v]
            print(f"      {v}: total {w['total_mm']:.4f} within1 {w['within_1mm_mm']:.4f} within1.5 {w['within_1_5mm_mm']:.4f} nearest {w['nearest_point_mm']:.4f} pieces {w['pieces']}")
        print("      second look:", {k: round(v, 4) for k, v in m[key]["second look: distance of what is gone from the nearest piece of the other state"].items()})
        for p in m[key]["parts_with_a_piece_within_1mm"]:
            print("      part within 1 mm:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in p.items()})
        print("      the colleague's parts within 1 mm:", [
            {k: p[k] for k in ("mm", "pieces", "across_mm", "x", "y", "nearest_to_fovea_mm", "mm_within_1mm (middle of the piece)")}
            for p in cc.get("parts_within_1mm", [])
        ])
    for key, ck in (("A_not_G", "not asked: A_holds_and_G_does_not_within_1mm_mm"), ("A_not_D", "not asked: A_holds_and_D_does_not_within_1mm_mm"),
                    ("D_not_G", "not asked: D_holds_and_G_does_not_within_1mm_mm")):
        t = m[key][MAIN]
        print(f"   {key}: mine total {t['total_mm']:.4f} within 1 mm {t['within_1mm_mm']:.4f} within 1.5 {t['within_1_5mm_mm']:.4f} / colleague within 1 mm {c.get(ck)}")
print("largest difference of a length or distance, mm:", worst)

print()
print("=== 2. the rows of the table beside the records ===")
rows = {}
for line in table:
    mm = re.match(r"^\| (\d{4}) \| ([^|]+) \| (.+) \|$", line)
    if mm and len(line.split("|")) == 13:
        cells = [x.strip() for x in line.strip("|").split("|")]
        rows[int(cells[0])] = cells
print("rows found:", len(rows), sorted(rows))
bad = 0
for eye, cells in sorted(rows.items()):
    e = eyes[eye]
    want = [
        e["G_not_A"]["total_mm"], e["G_not_A"]["within_1mm_mm"], e["G_not_A"]["within_1_5mm_mm"], e["G_not_A"]["nearest_mm"],
        e["D_not_A"]["total_mm"], e["D_not_A"]["within_1mm_mm"], e["D_not_A"]["within_1_5mm_mm"], e["D_not_A"]["nearest_mm"],
    ]
    got = [float(x) for x in cells[2:10]]
    for w, g in zip(want, got):
        if abs(round(w, 2) - g) > 0.0051:
            bad += 1
            print("   row", eye, "differs:", w, g)
    if int(cells[10]) != e["left_on_no_way_in_what_is_saved_under_A_pieces"]:
        bad += 1
        print("   row", eye, "left standing differs")
    src = "built" if e["built_by_me"] else "checker"
    if (src == "built") != cells[1].startswith("built"):
        bad += 1
        print("   row", eye, "source differs")
print("cells of the 22 rows that differ from the records:", bad)

print()
print("=== 3. the summary, recomputed from the 22 records (4 decimals as they stand) ===")
order = sorted(eyes)
print("eyes:", len(order), order)
print("built by the colleague:", sum(eyes[e]["built_by_me"] for e in order), "checker's:", [e for e in order if not eyes[e]["built_by_me"]])


def stat(vals):
    return f"mean {sum(vals) / len(vals):.4f} least {min(vals):.4f} most {max(vals):.4f}"


res = {}
for key in ("G_not_A", "D_not_A"):
    g = {e: eyes[e][key] for e in order}
    w1 = {e: g[e]["within_1mm_mm"] for e in order}
    w15 = {e: g[e]["within_1_5mm_mm"] for e in order}
    near = {e: g[e]["nearest_mm"] for e in order}
    tot = {e: g[e]["total_mm"] for e in order}
    res[key] = (w1, w15, near, tot)
    print(key)
    print("   total:", stat(list(tot.values())))
    print("   share %:", stat([g[e]["share_of_the_superficial_bed_in_what_is_saved_%"] for e in order]))
    print("   share % recomputed (total / bed of the holder):", stat([100 * tot[e] / eyes[e]["superficial_bed_mm_in_what_is_saved"][key[0]] for e in order]))
    print("   parts:", stat([g[e]["parts"] for e in order]))
    print("   within 1.0:", stat(list(w1.values())), "| eyes with any:", [(e, w1[e]) for e in order if w1[e] > 0])
    print("      the most:", max(w1.items(), key=lambda kv: kv[1]))
    print("   within 1.5:", stat(list(w15.values())), "| eyes with any:", len([e for e in order if w15[e] > 0]), "none in", [e for e in order if w15[e] == 0])
    print("      the most:", max(w15.items(), key=lambda kv: kv[1]))
    print("   nearest:", stat(list(near.values())), "| the nearest:", min(near.items(), key=lambda kv: kv[1]))
    print("   eyes whose nearest piece is nearer than 0.7/0.8/0.9/1.0/1.1/1.2/1.5:",
          [sum(v < lim for v in near.values()) for lim in (0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.5)])
    print("   eyes nearer than 1.0 by the nearest point:", [e for e in order if near[e] < 1.0])
    sh = {e: g[e].get("share_of_the_superficial_bed_within_1mm_%") for e in order}
    print("   most share of the bed within 1 mm, %:", max((v, e) for e, v in sh.items() if v is not None), "| eyes without that number:", [e for e in order if sh[e] is None])
    widths = sorted(p["across_mm"] for e in order for p in g[e].get("parts_within_1mm", []))
    print("   parts with a piece within 1 mm:", len(widths), "across:", widths)
    lens = sorted((p["mm_within_1mm (middle of the piece)"], e) for e in order for p in g[e].get("parts_within_1mm", []))
    print("   their lengths within 1 mm:", lens)
    cut = {e: g[e].get("within_1mm_mm (pieces cut at the circle)") for e in order}
    print("   cut at the circle, largest change of a length within 1.0:", max(abs(cut[e] - w1[e]) for e in order if cut[e] is not None),
          "| eyes that change sides:", [e for e in order if cut[e] is not None and (cut[e] > 0) != (w1[e] > 0)],
          "| eyes without a cut number:", [e for e in order if cut[e] is None])
    cut15 = {e: g[e].get("within_1_5mm_mm (pieces cut at the circle)") for e in order}
    have = [e for e in order if cut15[e] is not None]
    print("   cut at the circle of 1.5: eyes with a number", len(have), "largest change", max(abs(cut15[e] - w15[e]) for e in have),
          "| change sides:", [e for e in have if (cut15[e] > 0) != (w15[e] > 0)])
g1, d1 = res["G_not_A"][0], res["D_not_A"][0]
g15, d15 = res["G_not_A"][1], res["D_not_A"][1]
either = [e for e in order if g1[e] > 0 or d1[e] > 0]
both = [e for e in order if g1[e] > 0 and d1[e] > 0]
print("either within 1.0:", len(either), either, "| both:", len(both), both)
e15 = [e for e in order if g15[e] > 0 or d15[e] > 0]
print("either within 1.5:", len(e15), "| neither:", [e for e in order if e not in e15], "| both:", len([e for e in order if g15[e] > 0 and d15[e] > 0]))
print("mean within 1.5 over 22: G", sum(g15.values()) / 22, "D", sum(d15.values()) / 22)
print("left standing under A:", {e: eyes[e]["left_on_no_way_in_what_is_saved_under_A_pieces"] for e in order if eyes[e]["left_on_no_way_in_what_is_saved_under_A_pieces"] != 0} or "0 in all 22")
print("left standing, build records A:", [(e, eyes[e]["builds"]["A"]["left_on_no_way_in_what_is_saved"], eyes[e]["builds"]["A"]["left_on_no_way_in_the_built_box"]) for e in order][:3])
print("   any nonzero in built box under A:", [e for e in order if any(v not in (0, 0.0, {}, [], None) for v in eyes[e]["builds"]["A"]["left_on_no_way_in_the_built_box"].values())])
print("bound of A and G:", sorted({(eyes[e]["builds"]["A"]["bound_mm"], eyes[e]["builds"]["G"]["bound_mm"], eyes[e]["builds"]["D"]["bound_mm"]) for e in order}, key=str))
print("params:", sorted({json.dumps([eyes[e]["builds"][s]["params"] for s in "DAG"]) for e in order}))
print("bed0 of the builds:", sorted({json.dumps([eyes[e]["builds"][s]["bed0"] for s in "DAG"]) for e in order}))
print("D lacks nothing that both G and A... the three of five against D that G lacks too:")
for e in [x for x in order if d1[x] > 0]:
    print("   eye", e, "D not A within 1:", d1[e], "| D not G within 1:", eyes[e].get("not asked: D_holds_and_G_does_not_within_1mm_mm"),
          "| G not A within 1:", g1[e], "| G not D:", eyes[e].get("not asked: G_holds_and_D_does_not_within_1mm_mm"))
print("A holds and G does not within 1 mm, by eye:", {e: eyes[e].get("not asked: A_holds_and_G_does_not_within_1mm_mm") for e in order if eyes[e].get("not asked: A_holds_and_G_does_not_within_1mm_mm")})
print("A holds and D does not within 1 mm, by eye:", {e: eyes[e].get("not asked: A_holds_and_D_does_not_within_1mm_mm") for e in order if eyes[e].get("not asked: A_holds_and_D_does_not_within_1mm_mm")})
print("the same vessel cut otherwise / drawn pieces without a partner, any eye:",
      {e: (eyes[e][k]["pieces_the_same_vessel_cut_otherwise (all beds)"], eyes[e][k]["drawn_pieces_without_a_partner"]) for e in order for k in ("G_not_A", "D_not_A")
       if eyes[e][k]["pieces_the_same_vessel_cut_otherwise (all beds)"] or eyes[e][k]["drawn_pieces_without_a_partner"]} or "none")
print("summary block of the records:")
for key in ("G_not_A", "D_not_A"):
    s = rec["summary"][key]
    print("  ", key, {k: s[k] for k in ("total_mm", "share_%", "parts", "within_1mm_mm", "within_1_5mm_mm", "nearest_mm")})
print("sentence:", rec["summary"]["sentence_for_users"])
