"""What the pixel scores weigh: planted marks made of the real TRAINING labels themselves (numbers only)."""
import json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, str(Path(__file__).resolve().parent))
import vlib as v
out = {}
rs = v.rose1("SVC", "train")
def m(f):
    return float(np.mean([f(s) for s in rs]))
E = np.ones((3, 3), bool)
out["rose1_svc_training"] = dict(
    thick_alone=m(lambda s: v.dice(s["thick"] & s["valid"], s["target"] & s["valid"])),
    thick_and_every_line_one_pixel_beside=m(lambda s: v.dice((s["thick"] | np.roll(s["centre"], 1, axis=1)) & s["valid"], s["target"] & s["valid"])),
    thick_grown_by_a_pixel_and_the_lines=m(lambda s: v.dice((ndi.binary_dilation(s["thick"], structure=E) | s["centre"]) & s["valid"], s["target"] & s["valid"])),
    thick_grown_by_a_pixel_on_one_side_and_the_lines=m(lambda s: v.dice((s["thick"] | np.roll(s["thick"], 1, axis=1) | s["centre"]) & s["valid"], s["target"] & s["valid"])),
    thick_shrunk_by_a_pixel_and_the_lines=m(lambda s: v.dice((ndi.binary_erosion(s["thick"], structure=E) | s["centre"]) & s["valid"], s["target"] & s["valid"])),
    lines_alone=m(lambda s: v.dice(s["centre"] & s["valid"], s["target"] & s["valid"])),
    share_of_the_label_that_is_thick=m(lambda s: float((s["thick"] & s["valid"]).sum() / (s["target"] & s["valid"]).sum())))
oc = v.octa500("train", 4)
def mo(f):
    return float(np.mean([f(s) for s in oc]))
out["octa500_training_every_fourth_eye"] = dict(
    one_pixel_wider_on_one_side=mo(lambda s: v.dice(s["target"] | np.roll(s["target"], 1, axis=1), s["target"])),
    one_pixel_wider_on_every_side=mo(lambda s: v.dice(ndi.binary_dilation(s["target"], structure=E), s["target"])),
    moved_by_one_pixel=mo(lambda s: v.dice(np.roll(s["target"], 1, axis=1), s["target"])))
gi = v.giarratano("train")
out["giarratano_training"] = dict(moved_by_one_pixel=float(np.mean([v.dice(np.roll(s["target"], 1, axis=1), s["target"]) for s in gi])),
                                  one_pixel_wider_on_every_side=float(np.mean([v.dice(ndi.binary_dilation(s["target"], structure=E), s["target"]) for s in gi])))
(v.OUT / "label_planted.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
