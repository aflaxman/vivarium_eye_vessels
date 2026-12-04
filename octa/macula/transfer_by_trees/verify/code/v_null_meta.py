"""meta.json for the four sets of the null root (verify/work/null2/sets/U/*), so that the harness can read them: the
entries that enter a run (layout, pixel size, device, slab, labels) are those of the builder's U set of the same
recipe; name and source say what the set is. Then the harness's own check of the layout, the count of pictures, the
eyes of the threshold pictures, and label statistics beside the builder's U set. No PyTorch.

    octa/eval/venv/bin/python -I -B verify/code/v_null_meta.py  ->  verify/work/v_null_sets.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SCRATCH = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad")
STAGE = SCRATCH / "octa/macula/transfer_by_trees"
sys.dont_write_bytecode = True
sys.path.insert(0, str(SCRATCH / "octa/eval/code"))
import simset  # noqa: E402  (the harness's; no PyTorch)

BASE = sys.argv[1] if len(sys.argv) > 1 else "null2"  # null2: the first draw (numbers 7501 to 7524); null3: the second (8501 to 8524)
POLICY = {"g1lumen_units_inner": "large", "g1_units_svc": "all", "g1s_units_svc": "thick_thin", "g1_units_dvc": "thin"}
out = {}
for name, policy in POLICY.items():
    theirs = json.loads((STAGE / "build/sets/U" / name / "meta.json").read_text())
    folder = STAGE / f"verify/work/{BASE}/sets/U" / name
    meta = {k: theirs[k] for k in ("layout", "pixel_size_um", "device", "slab", "field_mm", "form", "labels")}
    meta.update(name=f"{BASE}_U_{name}", images=len(list((folder / "images").glob("*.png"))),
                source="the checker's NULL set: the trees of the builder's U set (eyes 6501 to 6524 under U.json), ANOTHER draw of the capillary bed and of the noise (the eyes lie in the bed generator's "
                       "cache under the numbers 7501 to 7524); renderer, device, form and label rules the builder's. In no table of the experiment.",
                copies_the_recipe_of=f"octa/macula/transfer_by_trees/build/sets/U/{name}")
    (folder / "meta.json").write_text(json.dumps(meta, indent=1))
    got = simset.check(folder, [policy])
    ids = got["ids"]
    row = {"pictures": len(ids), "eyes": len({i.split("_")[0] for i in ids}), "threshold_pictures": ids[-9:], "fingerprint": simset.fingerprint(folder, policy)}
    for sub in simset.POLICY_FOLDERS[policy]:
        mine = [float((np.asarray(Image.open(folder / "labels" / sub / f"{i}.png").convert("L")) > 127).mean()) for i in ids]
        b = STAGE / "build/sets/U" / name
        bids = sorted(p.stem for p in (b / "images").glob("*.png"))
        other = [float((np.asarray(Image.open(b / "labels" / sub / f"{i}.png").convert("L")) > 127).mean()) for i in bids]
        row[f"label_fraction_{sub}"] = {"null": float(np.mean(mine)), "builders_U": float(np.mean(other))}
    grey = [float(np.asarray(Image.open(folder / "images" / f"{i}.png").convert("L")).mean()) for i in ids]
    bgrey = [float(np.asarray(Image.open(STAGE / "build/sets/U" / name / "images" / f"{i}.png").convert("L")).mean()) for i in sorted(p.stem for p in (STAGE / "build/sets/U" / name / "images").glob("*.png"))]
    row["mean_grey"] = {"null": float(np.mean(grey)), "builders_U": float(np.mean(bgrey))}
    out[name] = row
    print(name, row)
(STAGE / f"verify/work/v_{BASE}_sets.json").write_text(json.dumps(out, indent=1))
