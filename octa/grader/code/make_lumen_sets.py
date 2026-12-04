"""Two comparison sets that are NOT made by a rule of the picture: the label of round 2's large2 SETS (the set maker's network
form: arteries and veins from a lumen of 18.2 um, strokes by his width model of the renderer) on the pictures of the form "all".

    /opt/vev/bin/python -I -B make_lumen_sets.py      -> sets/g1lumen_<pattern>_inner, out/sets/g1lumen_<pattern>_inner.json

That label is made from the network alone: it does not depend on the acquisition, and it does not depend on the form either (no
capillary reaches 18.2 um, and arteries and veins are shown by every form), so the label files of r2_<pattern>_loss_inner_large2
are the label of the same eyes in the form "all". Nothing is computed here but statistics: pictures are copied from
r2_<pattern>_all_inner, labels from r2_<pattern>_loss_inner_large2, byte for byte. The sets exist to tell, in a training on
OCTA-500, the form of the label (cut by lumen against read from the picture: g1_<pattern>_inner) from the pictures (form "all"
against "loss": r2_<pattern>_loss_inner_large2). The lumen cut and the width model are numbers of the renderer, calibrated by the
set maker on pictures of the form "loss"; they were not calibrated again for the form "all".
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gpaths as g

lm = g.set_maker("label_measures")
rule = json.loads((g.R2SETS / "work" / "large2" / "rule.json").read_text())
numbers = dict(D_STAR_UM=rule["rendered"]["D_STAR_UM"], WIDTH_W0_UM=rule["rendered"]["WIDTH_W0_UM"], WIDTH_A=rule["rendered"]["WIDTH_A"], STROKE_MARGIN_PX=rule["STROKE_MARGIN_PX"], Z_STAR=rule["Z_STAR"])
for pattern in ("units", "sprouts"):
    pictures, labels = g.R2SETS / f"r2_{pattern}_all_inner", g.R2SETS / f"r2_{pattern}_loss_inner_large2"
    target = g.SETS / f"g1lumen_{pattern}_inner"
    ids = sorted(p.stem for p in (pictures / "images").glob("*.png"))
    assert ids == sorted(p.stem for p in (labels / "labels" / "large").glob("*.png")) and len(ids) == 96
    records = {}
    for sid in ids:
        for sub, source in (("images", pictures / "images"), ("labels/large", labels / "labels" / "large")):
            (target / sub).mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source / f"{sid}.png", target / sub / f"{sid}.png")
        mask = np.asarray(Image.open(target / "labels" / "large" / f"{sid}.png")) > 127
        records[sid] = dict(large=lm.mask_measures(mask), removed_by_the_truth={})
    source_meta = json.loads((pictures / "meta.json").read_text())
    meta = {k: source_meta[k] for k in ("layout", "pixel_size_um", "device", "slab", "field_mm", "capillaries", "instrument", "form", "images_show", "eyes", "samples", "mirrored", "validation") if k in source_meta}
    meta.update(
        name=target.name, images=len(ids), pictures_from=pictures.name, labels_from=labels.name, variant="lumen",
        labels={"large": (f"NOT a rule of the picture: the label of the set {labels.name} of round 2 (the set maker's large2 in its network form), byte for byte: arteries and veins of both slabs with a lumen of "
                          f"{numbers['D_STAR_UM']:g} um or more, each drawn sqrt({numbers['WIDTH_W0_UM']:g}^2 + ({numbers['WIDTH_A']:g} x lumen)^2) um less {numbers['STROKE_MARGIN_PX']:g} px wide. The label is made from the network and is the "
                          "same for every acquisition and for both forms of the renderer.")},
        variant_reason="a comparison set: the label cut by lumen on the pictures of the form 'all', to tell the form of the label from the pictures in a training on OCTA-500",
        source="grader model, stage 1 (octa/grader/rules_answer.md): pictures of " + pictures.name + " and labels of " + labels.name + ", both of round2/judging/sets, copied byte for byte",
        renderer_numbers_in_this_label=numbers, labels_differ_between_acquisitions="no: one label per eye")
    (target / "meta.json").write_text(json.dumps(meta, indent=1))
    (g.OUT / "sets" / f"{target.name}.json").write_text(json.dumps(dict(set=target.name, pictures_from=pictures.name, labels_from=labels.name, parameters=numbers, pictures=records), indent=1))
    print(target.name, "fraction %.4f" % np.mean([r["large"]["fraction"] for r in records.values()]), "skeleton %.2f mm/mm2" % np.mean([r["large"]["skeleton_mm_per_mm2"] for r in records.values()]),
          "stroke %.2f px" % np.mean([r["large"]["width_px"] for r in records.values()]))
