"""The stroke of the traced label by the measure that gave 1.66 px on the hand tracings of Giarratano et al.
(area over skeleton length, regions of 91 px; out/real_reference.json, regions 1 to 30): at which width a
capillary has to be drawn so that rendered beds give the same number.

    python -I work/stroke.py -> out/stroke.json

AngioVue, units eyes 9001 and 9003 (round 1; no design under judgement), noise seed 1, five regions per picture
cut as the measuring judge cuts them (measure_run.region_tiles). The width is read off for the form after the
loss, which is the form the traced label is defined for."""
import json
import sys
from pathlib import Path

import numpy as np
from skimage.morphology import skeletonize

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import instrument_stats as st  # noqa: E402
import octa_render as R  # noqa: E402

sys.path.insert(0, str(st.MEASURE_CODE))
import measure_run as mr  # noqa: E402

NOMINAL = (1.3, 1.45, 1.55, 1.66, 1.9, 2.3)
out: dict = {"target_px": R.TRACE_TARGET_PX, "nominal_px": list(NOMINAL), "measured_px": {"all": [], "loss": []}, "label_fraction": {"all": [], "loss": []}}
per_form: dict = {"all": {n: [] for n in NOMINAL}, "loss": {n: [] for n in NOMINAL}}
fraction: dict = {"all": {n: [] for n in NOMINAL}, "loss": {n: [] for n in NOMINAL}}
for eye in (9001, 9003):
    scene = R.build_scene(R.load_network(HERE / "units_ref" / "networks" / f"{eye}_fovea3mm"), "angiovue_3mm")
    for form in ("all", "loss"):
        shot = R.render(scene, 1, form)
        for nominal in NOMINAL:
            R.TRACE_STROKE_PX = nominal
            traced = R.labels(scene, shot)["traced_superficial"]
            p = traced.shape[0]
            for name, tile in mr.region_tiles(traced, p // 2, p // 2).items():
                per_form[form][nominal].append(float(tile.sum() / max(st.ms.skeleton_length_px(skeletonize(tile)), 1)))
                fraction[form][nominal].append(float(tile.mean()))
    out["loss_number"] = scene.counts["loss_number"]
    del scene
for form in ("all", "loss"):
    out["measured_px"][form] = [float(np.median(per_form[form][n])) for n in NOMINAL]
    out["label_fraction"][form] = [float(np.median(fraction[form][n])) for n in NOMINAL]
    print(form, "nominal", NOMINAL, "measured stroke (median of 10 regions)", [round(v, 3) for v in out["measured_px"][form]], "label fraction", [round(v, 3) for v in out["label_fraction"][form]])
out["width_that_gives_the_target_px"] = float(np.interp(R.TRACE_TARGET_PX, out["measured_px"]["loss"], NOMINAL))
out["label_fraction_at_that_width"] = float(np.interp(out["width_that_gives_the_target_px"], NOMINAL, out["label_fraction"]["loss"]))
print("width that gives", R.TRACE_TARGET_PX, "px after the loss:", round(out["width_that_gives_the_target_px"], 3), "label fraction there", round(out["label_fraction_at_that_width"], 3))
(HERE / "out" / "stroke.json").write_text(json.dumps(out, indent=1) + "\n")
