"""Tests of what stage 2 added to the tool: cost_measure against stats.measure, gain_of against forms.unit_v,
the design (every point inside its box, the same points for W-D17 and W-I1).

    run.sh test_fit.py      -> out/test_fit.json
"""
import json
import sys
from dataclasses import replace

import numpy as np

from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fitlib as fl  # noqa: E402
from fitlib import C, F, L, stats

checks = []


def check(name, ok, detail=""):
    checks.append({"name": name, "ok": bool(ok), "detail": detail})
    print(("ok   " if ok else "FAIL ") + name + (": " + detail if detail else ""), flush=True)


for name, kind in (("giarratano", "hand_w"), ("octagon", "self_w")):
    device = fl.DEVICE[name]
    whole = name != "giarratano"
    item = L.items(name, "fit")[2]
    lay = L.load_layout(L.layout_path(name, item["key"], kind))
    scene = F.layout_scene(lay, device, rules=(F.Looks("d17"), F.Looks("i1"), fl.LIGHT[device]), keep_cover=False)
    display = C.display_of(name)
    worst = 0.0
    for f in fl.FORMS:
        theta = fl.master_design(device, f, whole, 6)[3]
        form, shown, shift = fl.form_of(device, f, theta, display, scene.device.smooth_px)
        shot = F.acquire(scene, form, 5, shown, gain_v=fl.gain_of(form, scene.slab[1]))
        a, b = stats.measure(shot["image"], item["um"], device, whole), fl.cost_measure(shot["image"], item["um"], device, whole)
        same = all((a[k] is None and b[k] is None) or (a[k] is not None and b[k] is not None and a[k] == b[k]) for k in fl.COST_KEYS)
        check(f"{name} {f}: cost_measure equals stats.measure in {len(fl.COST_KEYS)} statistics", same, json.dumps({k: b[k] for k in ("ridge_over_W", "ridge_beading_cv", "wide_grain_cv", "wide_edge_um")}, default=float))
        if form.looks_max is None or form.speckle_depth_um > 0:
            mine, theirs = fl.gain_of(form, scene.slab[1]), F.unit_v(form, slab_below_um=max(0.0, scene.slab[1] - 70.0))
            worst = max(worst, abs(mine / theirs - 1.0))
            check(f"{name} {f}: gain_of within 1 % of forms.unit_v", abs(mine / theirs - 1.0) < 0.01, f"{mine:.4f} against {theirs:.4f}")
        else:
            check(f"{name} {f}: gain_of is forms.unit_v where no Monte Carlo is needed", fl.gain_of(form, scene.slab[1]) == F.unit_v(form))
    for f in fl.FORMS:
        design = fl.master_design(device, f, whole, 40)
        box = fl.box_of(device, f)
        inside = all(box[k][0] <= t[k] <= box[k][1] for t in design for k in t)
        check(f"{name} {f}: 40 design points inside the box, dims {fl.dims_of(f, whole)}", inside and all(set(t) == set(fl.dims_of(f, whole)) for t in design))
    check(f"{name}: W-D17 and W-I1 have the same design", fl.master_design(device, "W-D17", whole, 40) == fl.master_design(device, "W-I1", whole, 40))
failed = [c["name"] for c in checks if not c["ok"]]
(fl.OUT / "test_fit.json").write_text(json.dumps({"checks": checks, "failed": failed}, indent=1) + "\n")
print(f"{len(checks) - len(failed)} of {len(checks)} checks hold")
