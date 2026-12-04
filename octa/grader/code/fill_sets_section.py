"""Section 8 of rules_answer.md, written again from the files under out/ (the tables by fill_answer.sets_table; the counts of the
checks from out/check_sets.json and out/harness_check.json). The sentences are fixed text; every number in them that can change
with the sets is read from a file.

    /opt/vev/bin/python -I -B fill_sets_section.py ["sentence on the harness's real command"]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fill_answer as F
import gpaths as g

p = g.HOME / "rules_answer.md"
s = p.read_text()
start = s.index("## 8. The sets")
end = s.index("## 9. Variants and the trainings I propose")
check = json.loads((g.OUT / "check_sets.json").read_text())
harness = json.loads((g.OUT / "harness_check.json").read_text())
stats = json.loads((g.OUT / "set_statistics.json").read_text())
blocks = {k: v["blocks_of_2_x_2_in_the_thin_label_per_picture"] for k, v in check.items() if "blocks_of_2_x_2_in_the_thin_label_per_picture" in v}
svc = [v for k, v in blocks.items() if k.startswith("g1_") and k.endswith("svc")]
dvc = [v for k, v in blocks.items() if k.endswith("dvc")]
others = [v for k, v in blocks.items() if k.endswith("svc") and not k.startswith("g1_")]
passes = sum(1 for v in harness.values() if v.get("passes"))
faults = sum(v["fault_count"] for v in check.values())
fits = all(v[n]["pictures_where_the_label_fits_its_picture_better"] == v[n]["of"] == 96 for v in check.values() for n in v["labels"])
empty = sum(sum(e["pictures_with_an_empty_label"].values()) for e in stats.values())
zone = min(e["share_of_the_rules_marks_that_the_truth_took_away"].get("zone_found", 1.0) for e in stats.values())
thick = check["g1_units_svc"]["thick"]
full = sys.argv[1] if len(sys.argv) > 1 else "@@HARNESS_FULL@@"
verify = json.loads((g.OUT / "verify_sets.json").read_text())
verify_sets = len(verify)
verify_n = sum(len(v) for v in verify.values())
verify_bad = sum(1 for v in verify.values() for x in v.values() if (x is False) or (x is not True and x != 0))


def value(name: str, label: str, quantity: str, column: str = "now") -> float:
    return next(r[column] for r in stats[name]["table"] if r["label"] == label and r["quantity"] == quantity)


intro = f"""## 8. The sets

All under `octa/grader/sets/`, in the harness's layout: 96 pictures each (24 eyes, the acquisitions of round 2), the pictures
of the named set of round 2 copied byte for byte, nothing rendered. A label is made from its own picture, so the labels of
two acquisitions of an eye differ. Tags: `g1_<pattern>_<slab>` the fitted rules; `g1s_`, `g1l_` the stricter and looser
variant; `g1w_` the wandering lines; `g1lumen_<pattern>_inner` two comparison sets that are NOT made by a rule of the picture
(the lumen-cut label of round 2's large2 sets on the pictures of the form "all"; section 9). Slabs: `svc` carries `all` (for the test giarratano) and `thick`, `thin`
(rose1_svc); `dvc` carries `thin` (rose1_dvc); `inner` carries `large` (octa500_3m). The last tenth of the names are the eyes
6323 and 6324, whole, as in round 2. Pictures with an empty label: {empty}; the zone was found in {'every deep picture' if zone == 1.0 else f'{zone:.2f} of the deep pictures'}.

Checks.
- The harness's own check: `code/harness_check.py` calls the harness's functions in the order of its command
  (`simset.check` on the folder; for each test whose policy the set supplies, the size of the pictures against the training
  window and `simset.load` of a validation sample) without loading PyTorch: {passes} of {len(harness)} pass, with no warning of slab or
  device for the tests a set is meant for (`out/harness_check.json`). {full}
- Mine (`code/check_sets.py`, `out/check_sets.json`): every picture is its source file byte for byte; every label decodes, has
  the size of its picture, holds 0 and 255 only; every label fits its own picture better than the mirrored one {'in 96 of 96 pictures of every set' if fits else 'NOT in every picture'}
  (for example mean grey under `thick` of g1_units_svc {thick['mean_grey_under_the_label']:.0f} against {thick['under_the_label_flipped']:.0f} under the flipped label), for odd and even
  seeds; no marked pixel of `all` lies more than 2 px from the truth and no marked line pixel off it (the wandered lines are not
  asked this); no two acquisitions of an eye share a label (but in the two sets g1lumen, whose label is of the eye). Faults: {faults} in {len(check)} sets. The thin labels are one pixel wide but for
  blocks of 2 x 2 pixels that the thinning leaves at branchings: {min(svc):.1f} to {max(svc):.1f} to a picture in the superficial sets g1
  ({min(others):.1f} to {max(others):.1f} in their variants), {min(dvc):.1f} to {max(dvc):.1f} in the deep sets; the hand-drawn lines of ROSE-1 hold 0.6.
- The files are what the code gives (`code/verify_sets.py`, `out/verify_sets.json`): three pictures of every set of the grader model (an odd seed, an
  even seed, a validation eye) were labelled again at the end and compared with the files pixel for pixel: {verify_n} labels of {verify_sets} sets,
  {verify_bad} differ.

"""
lumen = json.loads((g.OUT / "what_the_rules_mark_by_lumen.json").read_text())
lumen_rows = []
for set_name, label in (("g1_units_svc", "thick"), ("g1_sprouts_svc", "thick"), ("g1_units_svc", "thin"), ("g1_sprouts_svc", "thin"), ("g1_units_inner", "large"), ("g1_sprouts_inner", "large")):
    entry = lumen[set_name][label]
    by = {r["um_from"]: r["covered_share"] for r in entry["by_lumen_um"]}
    half = entry["lumen_at_which_half_is_covered_um"]
    lumen_rows.append(f"| {label}{' (a line within a pixel)' if label == 'thin' else ''}, `{set_name}` | " + " | ".join(f"{by[k]:.2f}" for k in (8, 10, 12, 14, 16, 18, 20, 23, 27, 35)) + f" | {half:.1f} um |")
lumen_rows = "\n".join(lumen_rows)
u, sp = "g1_units_svc", "g1_sprouts_svc"
outro = f"""
Reading of the statistics.
- The labels moved from "what the network holds" to near what the graders' labels hold. They are still above the real labels on
  these pictures: thick {value(u, 'thick', 'marked fraction'):.3f} (units) and {value(sp, 'thick', 'marked fraction'):.3f} (sprouts) against {value(u, 'thick', 'marked fraction', 'real'):.3f}; the lines {value(u, 'thin', 'lines, mm/mm2'):.1f} and {value(sp, 'thin', 'lines, mm/mm2'):.1f} against
  {value(u, 'thin', 'lines, mm/mm2', 'real'):.1f} mm/mm2; the deep lines {value('g1_units_dvc', 'thin', 'lines, mm/mm2'):.2f} and {value('g1_sprouts_dvc', 'thin', 'lines, mm/mm2'):.2f} against {value('g1_units_dvc', 'thin', 'lines, mm/mm2', 'real'):.2f}. The rules were fitted to mark the graders' amounts on REAL
  pictures (section 6: thick 0.157 against 0.157; lines 9.8 against 10.0 mm/mm2; deep 1.15 against 1.12), so the surplus is the
  pictures': at the graders' look they show more vessel than real pictures do.
- `all`: {value(u, 'all', 'marked fraction'):.3f} (units) and {value(sp, 'all', 'marked fraction'):.3f} (sprouts) of the picture against {value(u, 'all', 'marked fraction', 'real'):.3f} in the real regions; in regions of 91 px beside the
  fovea {value(u, 'all', 'marked fraction, regions beside the fovea (91 px)'):.3f} and {value(sp, 'all', 'marked fraction, regions beside the fovea (91 px)'):.3f} against {value(u, 'all', 'marked fraction, regions beside the fovea (91 px)', 'real'):.3f}. The skeleton: {value(u, 'all', 'skeleton, mm/mm2'):.1f} and {value(sp, 'all', 'skeleton, mm/mm2'):.1f} against {value(u, 'all', 'skeleton, mm/mm2', 'real'):.1f} mm/mm2.
- `large`: the picture form of large2 marks the graders' fraction ({value('g1_units_inner', 'large', 'marked fraction'):.3f} and {value('g1_sprouts_inner', 'large', 'marked fraction'):.3f} against {value('g1_units_inner', 'large', 'marked fraction', 'real'):.3f}) in fewer and wider pieces
  ({value('g1_units_inner', 'large', 'skeleton, mm/mm2'):.2f} and {value('g1_sprouts_inner', 'large', 'skeleton, mm/mm2'):.2f} mm/mm2 at {value('g1_units_inner', 'large', 'stroke, px (area over skeleton)'):.2f} and {value('g1_sprouts_inner', 'large', 'stroke, px (area over skeleton)'):.2f} px against {value('g1_units_inner', 'large', 'skeleton, mm/mm2', 'real'):.2f} at {value('g1_units_inner', 'large', 'stroke, px (area over skeleton)', 'real'):.2f}). It does so on the real pictures too (2.16 mm/mm2
  at 2.71 px), more strongly here because these pictures show a vessel wider.
- The truth step is nearly empty (last column of the first table).

Read back by lumen (`code/what_rules_mark.py`, `out/what_the_rules_mark_by_lumen.json`; the truth is used for this table only,
no label is changed by it): the share of the lumen pixels of a class of lumen that a label covers, every fourth picture.

| label, set | 8-10 um | 10-12 | 12-14 | 14-16 | 16-18 | 18-20 | 20-23 | 23-27 | 27-35 | 35 and more | half covered at |
|---|---|---|---|---|---|---|---|---|---|---|---|
{lumen_rows}

So on these pictures the graders' `thick` is the vessels from about 13 to 14 um of lumen (the label before took every artery and
vein from 9 um), and large2 in its picture form marks from about 23 to 24 um (its cover of even the widest vessels stays at 0.8,
because its strokes are narrower than the lumen and break at crossings; half of 0.8 is reached near 23 um). The set maker's
lumen cut, calibrated on the pictures of the form "loss", was 18.2 um. A likely reason, not measured here: the form "all" shows
every capillary at full signal, the mean of the picture is higher, and the same vessel stands fewer SDs above it, so a rule
that reads the picture marks fewer large vessels there. These lumens are properties of the present pictures, not numbers of
the rules.

"""
p.write_text(s[:start] + intro + F.sets_table() + "\n" + outro + s[end:])
left = sorted(set(part for part in p.read_text().split("@@")[1::2]))
print("section 8 written; placeholders left:", left)
