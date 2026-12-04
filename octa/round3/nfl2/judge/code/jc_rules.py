"""Collect the rule tests: the same tissue in two fields, the reach with halos, the other beds without the bed.
    python jc_rules.py OUT.json"""
import json, re, sys
from pathlib import Path
J = Path(__file__).resolve().parent.parent
W = J / "work"
out = {"same_tissue": {"comparisons": 0, "pieces_held_against_each_other": 0, "not_the_same": [], "by_kind": {}, "eyes": []}, "reach": {}, "other_beds": {}}
KINDS = (("fovea3_in_fovea6", "3 mm at the fovea in the 6 mm field (concentric)"), ("fovea3_in_m4", "3 mm at the fovea in the 4 mm field about (0.5, 0) (shifted)"), ("odd3_in", "a 3 mm field about (0.137, -0.291) in a larger field (odd)"),
         ("nasal3_in", "the dense nasal 3 mm field about (1.45, 0.45) in the 6 mm field"), ("hs3_in_disc45", "a 3 mm field moved on the nerve head in the disc field"), ("hs3_in_beside6", "the same in a 6 mm field beside the head"),
         ("hca3_in", "a 3 mm field whose edge cuts the head (edge 0.2 mm inside the centre) in the 6 mm field beside the head"), ("hcb3_in", "a 3 mm field whose lower edge cuts the head in the 6 mm field beside the head"),
         ("temporal", "two 3 mm fields at the temporal edge"))
for p in sorted((W / "same").glob("*.json")):
    if p.name.startswith("probe"):
        continue
    d = json.loads(p.read_text())
    kind = next((label for key, label in KINDS if key in p.name), "other")
    k = out["same_tissue"]["by_kind"].setdefault(kind, {"comparisons": 0, "pieces": 0, "not_the_same": 0, "eyes": []})
    eye = int(p.name[:4]); k["comparisons"] += 1
    if eye not in k["eyes"]: k["eyes"].append(eye)
    if eye not in out["same_tissue"]["eyes"]: out["same_tissue"]["eyes"].append(eye)
    out["same_tissue"]["comparisons"] += 1
    bad = False
    for way in ("a_in_b", "b_in_a"):
        r = d[way]; out["same_tissue"]["pieces_held_against_each_other"] += r["pieces"]; k["pieces"] += r["pieces"]
        if r["without_the_same_piece"] or r["with_another_lumen"] or r["with_another_kind_bed_or_role"]:
            bad = True
            beds = {b: {x: v[x] for x in ("without", "another_lumen") if v.get(x)} for b, v in r["by_bed (pieces that are not drawn)"].items() if v.get("without") or v.get("another_lumen")}
            out["same_tissue"]["not_the_same"].append(dict(file=p.name, way=way, region=d["region"], without=r["without_the_same_piece"], another_lumen=r["with_another_lumen"], another_label=r["with_another_kind_bed_or_role"], by_bed=beds))
    k["not_the_same"] += bad
for p in sorted((W / "reach").glob("*_roles.json")):
    name = p.name.replace("_roles.json", "")
    d = json.loads(p.read_text()); s = d["summary"]
    pick = lambda key: {k: v for k, v in next(v for k_, v in s.items() if k_.startswith(key)).items() if k in ("pieces in either", "in NOW and not in REF", "in REF and not in NOW", "another lumen", "another kind, bed or role", "farthest inside the edge of what both save, of a piece that differs (um)")}
    row = dict(the_bed=pick("nerve fibre bed"), links=pick("links"), other_beds=pick("the other beds"), between_beds_without_links=pick("vessels between beds"), superficial=pick("superficial bed"), intermediate=pick("intermediate bed"), deep=pick("deep bed"), drawn=pick("drawn vessels"))
    st = W / "reach" / f"{name}_saved.json"
    if st.exists():
        t = json.loads(st.read_text())
        row["same_tissue_saved"] = {way: dict(pieces=t[way]["pieces"], without=t[way]["without_the_same_piece"], another_lumen=t[way]["with_another_lumen"]) for way in ("a_in_b", "b_in_a")}
    out["reach"][name] = row
for p in sorted((W / "other").glob("*.json")):
    d = json.loads(p.read_text()); s = d["summary"]
    g = lambda key: next(v for k, v in s.items() if k.startswith(key))
    row = {}
    for key, label in (("drawn vessels", "drawn"), ("superficial bed", "superficial"), ("intermediate bed", "intermediate"), ("deep bed", "deep"), ("vessels between beds", "between beds without the links (the ties of the bed among them)"),
                       ("nerve fibre bed", "the bed"), ("links", "links")):
        v = g(key)
        row[label] = {"pieces in either": v["pieces in either"], "only in the first": v["in NOW and not in REF"], "mm only in the first": v["mm in NOW and not in REF"], "only in the second": v["in REF and not in NOW"],
                      "mm only in the second": v["mm in REF and not in NOW"], "another lumen": v["another lumen"], "another label": v["another kind, bed or role"],
                      "farthest inside (um)": v["farthest inside the edge of what both save, of a piece that differs (um)"]}
    row["drawn and the three beds: pieces"] = sum(row[k]["pieces in either"] for k in ("drawn", "superficial", "intermediate", "deep"))
    row["drawn and the three beds: not the same piece with the same lumen and label"] = sum(row[k]["only in the first"] + row[k]["only in the second"] + row[k]["another lumen"] + row[k]["another label"] for k in ("drawn", "superficial", "intermediate", "deep"))
    out["other_beds"][p.name.replace(".json", "")] = row
Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
st = out["same_tissue"]
print("SAME TISSUE:", st["comparisons"], "comparisons,", st["pieces_held_against_each_other"], "pieces; eyes", sorted(st["eyes"]))
for k, v in st["by_kind"].items(): print("  ", k, "|", v["comparisons"], "comparisons |", v["pieces"], "pieces | not the same:", v["not_the_same"], "| eyes", sorted(v["eyes"]))
for r in st["not_the_same"]: print("   NOT THE SAME:", r)
print("REACH (a build with another halo against the reference): name | the bed: only here / only there / other lumen | links | other beds | farthest inside (um)")
for n, r in out["reach"].items():
    f = lambda d: f"{d['in NOW and not in REF']} / {d['in REF and not in NOW']} / {d['another lumen']}"
    far = max([v for v in (r["the_bed"].get("farthest inside the edge of what both save, of a piece that differs (um)"), r["links"].get("farthest inside the edge of what both save, of a piece that differs (um)")) if v is not None], default=None)
    print("  ", n, "|", f(r["the_bed"]), "|", f(r["links"]), "|", f(r["other_beds"]), "(superficial", f(r["superficial"]), "intermediate", f(r["intermediate"]), "deep", f(r["deep"]), "between beds", f(r["between_beds_without_links"]), ") |", None if far is None else round(far, 1))
print("OTHER BEDS (first network against second): name | drawn and the three beds: pieces; not the same | superficial only in first (mm) / only in second | intermediate | deep | between beds without the links: only in first / only in second")
for n, r in out["other_beds"].items():
    f = lambda k: f"{r[k]['only in the first']} ({r[k]['mm only in the first']:.3f} mm) / {r[k]['only in the second']} ({r[k]['mm only in the second']:.3f} mm) / lumen {r[k]['another lumen']}"
    print("  ", n, "|", r["drawn and the three beds: pieces"], ";", r["drawn and the three beds: not the same piece with the same lumen and label"], "|", f("superficial"), "|", f("intermediate"), "|", f("deep"), "|", f("between beds without the links (the ties of the bed among them)"))
