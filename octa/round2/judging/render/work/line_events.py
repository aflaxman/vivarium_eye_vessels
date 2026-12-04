"""What the judge's line detector finds in renders that have no motion: kinds of events, rows and columns.
Calibration eyes (round 1 units), noise seeds 1 and 2, every capillary and after the loss. -> out/line_events.json"""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import instrument_stats as st
import octa_render as R
from instrument_stats import ms, rd
out = {}
for name in sys.argv[1:] or ("angiovue_3mm", "triton_3mm"):
    counts = {"pictures": 0}
    where = []
    for eye in (9001, 9002, 9003, 9004):
        scene = R.build_scene(R.load_network(HERE / "units_ref" / "networks" / f"{eye}_fovea3mm"), name, label_layers=False)
        for seed in (1, 2):
            for form in ("all", "loss"):
                img = R.render(scene, seed, form).images["superficial"].astype(np.float32)
                valid = rd.valid_mask(name, img.shape)
                wide = ms.wide_vessels(img, scene.device.pitch_um, valid)
                v = wide["V"]
                counts["pictures"] += 1
                for axis, title in ((0, "rows"), (1, "cols")):
                    found = ms.line_events(img, valid, v, axis)
                    for kind in ("bright", "dark", "breaks", "events"):
                        counts[f"{title}_{kind}"] = counts.get(f"{title}_{kind}", 0) + int(found.get(kind, 0))
                    if found.get("events", 0):
                        where.append({"eye": eye, "seed": seed, "form": form, "axis": title, **{k: (int(v2) if isinstance(v2, (int, np.integer)) else v2) for k, v2 in found.items() if k in ("bright", "dark", "breaks", "events")}})
        del scene
    out[name] = {"counts": counts, "where": where}
    print(name, counts, flush=True)
    for w in where:
        print("   ", w, flush=True)
(HERE / "out" / "line_events.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
