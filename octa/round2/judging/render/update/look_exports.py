"""Grey scales of the two real AngioVue exports (numbers only): Giarratano regions 1 to 30 against regions cut
the same way from the ROSE-1 training scans. Which display relates them: a gain with clipping, or a curve?"""
import json, sys
from pathlib import Path
import numpy as np
OCTA = Path("/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa")
sys.path.insert(0, str(OCTA / "continuity/real/code"))
import pictures as pc, run_measure as rm
rd = pc.rd
qs = [1, 5, 25, 50, 75, 90, 95, 99, 99.9, 100]
def stats(img):
    img = np.asarray(img, float)
    return {"q": [float(np.percentile(img, q)) for q in qs], "at255": float((img >= 255).mean()), "ge250": float((img >= 250).mean()), "levels": int(len(np.unique(img))), "zero": float((img <= 0).mean())}
out = {}
g = [stats(rd.read_grey(i["slabs"]["superficial"])) for i in pc.giarratano()]
out["giarratano_regions_1_30"] = g
tiles = []
whole = []
for item in pc.rose1_training():
    img = rd.read_grey(item["slabs"]["superficial"])
    whole.append(stats(img))
    reg = pc.regions(img, item["um"], item["device"])
    for name, cut in rm.region_tiles(img, reg["zone_row"], reg["zone_col"]).items():
        if name != "fovea":
            tiles.append(stats(cut))
out["rose1_training_tiles_beside"] = tiles
out["rose1_training_whole"] = whole
for name, rows in out.items():
    q = np.median(np.array([r["q"] for r in rows]), axis=0)
    print(name, len(rows), "percentiles", dict(zip(qs, np.round(q, 1))), "| at 255:", round(float(np.median([r["at255"] for r in rows])), 4), ">=250:", round(float(np.median([r["ge250"] for r in rows])), 4), "levels:", np.median([r["levels"] for r in rows]), "zero:", round(float(np.median([r["zero"] for r in rows])), 4))
(OCTA / "round2/judging/render/update/out/look_exports.json").write_text(json.dumps(out) + "\n")
