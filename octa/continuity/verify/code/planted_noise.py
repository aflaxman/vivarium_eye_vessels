"""What floor noise alone does to the tracer's free ends and to the free ends at a cut: a closed net (no free
end is planted) under a floor of the level and grain of real pictures. Colleague's code and the verifier's.

    python planted_noise.py  -> out/planted_noise.json
"""
import json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
HERE = Path(__file__).resolve().parent
OCTA = HERE.parents[2]
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(OCTA / "continuity" / "real" / "code"))
import synth, vm
import cont_measures as cm
import tracer as tr
UM = synth.UM
rows = []
for level in (0.45, 0.55):
    for floor, sd in ((0.14, 0.0), (0.14, 0.04), (0.14, 0.056), (0.18, 0.056), (0.18, 0.073)):
        acc = {}
        for seed in range(3):
            g = synth.net(level=level, floor=floor, noise_sd=sd, seed=300 + seed)  # meshes of 80 um, no gap, no beading
            img = g["img"]
            inner = synth.inner_region(g)
            w = cm.white(img)
            fl = cm.floor(img, inner, w, UM)
            c = cm.crests(img, UM, inner, w)
            lines = tr.trace(img, UM, region=inner, crest=c)
            t = tr.tracing_measures(lines, UM, region=inner)
            s4 = cm.line_set(c, 0.4 * w, inner, UM)
            # which pieces carry the ends of the tracer's drawing
            lab, n = ndi.label(lines, structure=np.ones((3, 3), bool))
            size = np.bincount(lab.ravel(), minlength=n + 1)
            e = vm.ends_and_length(lines, UM, vm.erode(inner))
            small = vm.ends_and_length(lines & (size[lab] <= 4), UM, vm.erode(inner))
            ridge, bright = vm.ridges(img, UM)
            mine = vm.ends_and_length(vm.line_set(ridge, bright, 0.25 * w, inner), UM, vm.erode(inner))
            thr = vm.ends_and_length(vm.threshold_lines(img, UM, 0.4 * w, inner), UM, vm.erode(inner))
            for k, v in {"grain": fl["floor_grain"], "floor_level": fl["floor_level"], "tracer_ends_per_mm": t["ends_per_mm"], "tracer_length": t["length_mm_per_mm2"],
                         "tracer_ends_in_pieces_up_to_4px_share": small["ends"] / max(e["ends"], 1), "S0.4_ends_per_mm": s4["ends_per_mm"], "S0.4_length": s4["length_mm_per_mm2"],
                         "vm_ridge_0.25_ends_per_mm": mine["ends_per_mm"], "vm_threshold_0.4_ends_per_mm": thr["ends_per_mm"], "rater_share": cm.closed_share_curves(img, UM)["rater_rule"]}.items():
                acc.setdefault(k, []).append(v)
        row = {"line_level_W": level, "floor_W": floor, "noise_sd_W": sd, **{k: float(np.mean(v)) for k, v in acc.items()}}
        rows.append(row)
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items()}, flush=True)
(HERE.parent / "out" / "planted_noise.json").write_text(json.dumps(rows, indent=1))
