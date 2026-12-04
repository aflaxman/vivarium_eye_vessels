"""spokes.measure on the real superficial slabs: OCTAGON (Triton 3 mm, 36 healthy eyes), AROMA (PLEX Elite
3 mm, scans graded Good) and the 30 scans of the ROSE-1 training folder (AngioVue 3 mm; numbers only, no
file names, no positions).

    run.sh -I is not used: the pictures are read with Pillow only and nothing is executed from them.
    run.sh work/measure_real.py -> work/real_spokes.json
"""
import json, sys, time
from pathlib import Path
import numpy as np
import spokes
sys.path.insert(0, str(spokes.JUDGE))
import realdata as rd

OUT = Path(__file__).resolve().parent / "real_spokes.json"
done = json.loads(OUT.read_text()) if OUT.exists() else {}
for device in ("triton_3mm", "plex_3mm", "angiovue_3mm"):
    scans = rd.scans(device, quality=("Good",)) if device == "plex_3mm" else rd.scans(device)
    if device == "angiovue_3mm":
        scans = [s for s in scans if s["key"].startswith("train_")]
        assert all("/train/" in str(s["slabs"]["superficial"]) for s in scans) and len(scans) == 30
    block = done.setdefault(device, {})
    start = time.time()
    for k, item in enumerate(scans):
        key = f"rose1_training_{k:02d}" if device == "angiovue_3mm" else item["key"]
        if key in block:
            continue
        img = rd.read_grey(item["slabs"]["superficial"])
        valid = rd.valid_mask(device, img.shape)
        res = spokes.measure(img, item["um"], valid)
        block[key] = spokes.plain(res, with_crossings=device != "angiovue_3mm")
        if device == "angiovue_3mm":  # numbers only: the crossings without their places
            block[key]["crossings"] = [{q: v for q, v in c.items() if q not in ("row", "col", "theta_deg", "_course")} for c in spokes.plain(res)["crossings"]]
            for q in ("centre_row", "centre_col", "centre_used_row", "centre_used_col"):
                block[key]["picture"].pop(q, None)
    OUT.write_text(json.dumps(done, default=float) + "\n")
    print(device, len(block), "pictures", round(time.time() - start, 1), "s", flush=True)
