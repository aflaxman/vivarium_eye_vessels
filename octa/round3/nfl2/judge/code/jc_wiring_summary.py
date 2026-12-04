"""Summary of the wiring counts by kind of field (from work/wiring_all.json).   python jc_wiring_summary.py OUT.json"""
import json, re, sys
from pathlib import Path
W = Path(__file__).resolve().parent.parent / "work"
d = json.loads((W / "wiring_all.json").read_text())
KINDS = [("probe_", "PROBES (no model), all 18 together: without the bed, revive off, without the thinnest twigs"), ("first_", "first rebuild: the delivered 3 mm fields of eyes 6001 to 6008 and the disc fields of eyes 6802, 6803 built here"), ("r1_", "round 1's bed, 3 mm (delivered refined prototype)"), ("_fovea3", "3 mm at the fovea"), ("_fovea6", "6 mm at the fovea"), ("_m4", "4 mm about (0.5, 0)"),
         ("_odd3", "3 mm about (0.137, -0.291)"), ("_nasal3", "3 mm about (1.45, 0.45), where the bed is dense"), ("_disc45", "4.5 mm about the nerve head"), ("_hs3", "3 mm moved on the nerve head"),
         ("_hca3", "3 mm whose edge cuts the head (edge 0.2 mm inside the centre)"), ("_hcb3", "3 mm whose lower edge cuts the head"), ("_beside6", "6 mm beside the nerve head"), ("_tile_", "tiles of 6 mm of a 12 mm field"),
         ("temporal", "3 mm at and beyond the temporal edge"), ("superior", "3 mm at the superior edge"), ("edge_control", "control field")]
out = {}
for name, r in d.items():
    kind = next((label for key, label in KINDS if (name.startswith(key) if key.endswith("_") and not key.startswith("_") else key in name)), "other")
    k = out.setdefault(kind, dict(fields=0, eyes=[], B=dict(fields=0, blind_ends=0, islands=0, on_no_way_vessels=0, on_no_way_mm=0.0, of_the_bed_mm=0.0, one_sided=0, fields_not_clean=[]),
                                  mine=dict(fields=0, blind_ends=0, islands=0, on_no_way_pieces=0, on_no_way_mm=0.0, bed_pieces=0, link_pieces=0, fields_not_clean=[], saved_less_rim_bed_pieces=0, saved_less_rim_link_pieces=0, saved_less_rim_other_mm=0.0),
                                  B_saved_less_rim=dict(fields=0, on_no_way_vessels=0, on_no_way_mm=0.0, of_the_bed_mm=0.0), crossings_at_one_depth_with_the_bed=0))
    k["fields"] += 1
    m = re.search(r"(6\d{3})", name)
    if m and int(m.group(1)) not in k["eyes"]: k["eyes"].append(int(m.group(1)))
    b, s, o = r.get("B field proper"), r.get("B saved less rim"), r.get("mine")
    if b:
        B = k["B"]; B["fields"] += 1; B["blind_ends"] += b["blind_ends"]; B["islands"] += b["islands"]; B["on_no_way_vessels"] += b["on_no_way"]; B["on_no_way_mm"] += b["on_no_way_mm"]; B["one_sided"] += b["one_sided"]
        B["of_the_bed_mm"] += b["by_bed_mm"].get("nerve fibre layer", 0.0)
        if b["blind_ends"] or b["islands"] or b["on_no_way"] or b["one_sided"]: B["fields_not_clean"].append(name)
        k["crossings_at_one_depth_with_the_bed"] += sum(b["crossings_at_one_depth_with_the_bed"].values())
    if s:
        S = k["B_saved_less_rim"]; S["fields"] += 1; S["on_no_way_vessels"] += s["on_no_way"]; S["on_no_way_mm"] += s["on_no_way_mm"]; S["of_the_bed_mm"] += s["by_bed_mm"].get("nerve fibre layer", 0.0)
    if o:
        M = k["mine"]; M["fields"] += 1; M["blind_ends"] += o["blind_ends_field"]; M["islands"] += o["islands_certain_in_field"]; M["on_no_way_pieces"] += o["field"]["pieces"]; M["on_no_way_mm"] += o["field"]["mm"]
        M["bed_pieces"] += o["field"]["bed0"]["bed_pieces"]; M["link_pieces"] += o["field"]["bed0"]["link_pieces"]
        M["saved_less_rim_bed_pieces"] += o["saved_less_rim"]["bed0"]["bed_pieces"]; M["saved_less_rim_link_pieces"] += o["saved_less_rim"]["bed0"]["link_pieces"]; M["saved_less_rim_other_mm"] += o["saved_less_rim"]["mm"]
        if o["blind_ends_field"] or o["islands_certain_in_field"] or o["field"]["pieces"]: M["fields_not_clean"].append(name)
Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
print("| kind of field | fields; eyes | judge B, field proper: blind ends; islands; vessels on no way (mm; of the bed mm); one-sided | fields not clean | mine, field proper: blind ends; islands; pieces on no way (mm); of the bed + its links | mine, saved less 50 um: of the bed + links; all beds mm | crossings at one depth with the bed (B) |")
print("|---|---|---|---|---|---|---|")
tot = dict(fields=0, B=0, M=0)
for kind, k in out.items():
    B, M = k["B"], k["mine"]
    print("|", kind, "|", k["fields"], ";", len(k["eyes"]), "|", f"{B['blind_ends']}; {B['islands']}; {B['on_no_way_vessels']} ({B['on_no_way_mm']:.3f}; {B['of_the_bed_mm']:.3f}); {B['one_sided']}", "|", ", ".join(sorted(set(B["fields_not_clean"]) | set(M["fields_not_clean"]))) or "none", "|",
          f"{M['blind_ends']}; {M['islands']}; {M['on_no_way_pieces']} ({M['on_no_way_mm']:.3f}); {M['bed_pieces']} + {M['link_pieces']}", "|", f"{M['saved_less_rim_bed_pieces']} + {M['saved_less_rim_link_pieces']}; {M['saved_less_rim_other_mm']:.3f}", "|", k["crossings_at_one_depth_with_the_bed"], "|")
