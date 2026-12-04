"""How long a scene, an acquisition and a measurement take (a region and a scan)."""
import sys, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "code"))
import cases as C, forms as F, layouts as L, stats
from dataclasses import replace
for name, kind in (("giarratano", "hand_w"), ("octagon", "self_w")):
    device = C.EXPORT[name][0]
    item = L.items(name, "fit")[0]
    lay = L.load_layout(L.layout_path(name, item["key"], kind))
    light = F.candidates(device)["light (follow)"]
    t = time.time(); scene = F.layout_scene(lay, device, rules=(F.Looks("d17"), F.Looks("i1"), light.looks), name=item["key"]); t_scene = time.time() - t
    display = C.display_of(name)
    base = C.BASE[device]
    out = {}
    for label, form in (("d17", base), ("i1", replace(base, looks=F.Looks("i1"))), ("depth11", replace(base, speckle_depth_um=11.0)), ("light", replace(light, cv=base.cv)), ("lognormal", replace(base, law="lognormal")), ("d17 again B", replace(base, overlap_b=0.25))):
        t = time.time(); shot = F.acquire(scene, form, 1, display); ta = time.time() - t
        t = time.time(); m = stats.measure(shot["image"], item["um"], device, whole=name != "giarratano"); tm = time.time() - t
        out[label] = (round(ta, 2), round(tm, 2))
    print(name, kind, item["key"], "pieces", lay.pieces(), "cells", scene.cells, "scene %.1f s" % t_scene, out, flush=True)
    print("  display:", display)
    print("  measure keys:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in m.items()})
