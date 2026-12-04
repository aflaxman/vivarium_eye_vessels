"""The eyes of the panel by group: what the node tables hold (my count), so that a difference between the
groups of the unpaired panel can be told from a difference between their eyes. The node tables are the
colleague's kept ones (work/eyes/eye64xx.pkl; those of 6001 to 6008 were found equal to the engine's)."""
import json, pickle, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "code"))
import tree_count as TC
key = json.loads((HERE.parent / "key" / "key.json").read_text())["tiles"]
rows = {}
for tile, k in sorted(key.items()):
    if k["group"] == "real":
        continue
    nodes = pickle.loads((HERE.parent / "work" / "eyes" / f"eye{k['seed']}.pkl").read_bytes())
    cs = TC.crossings(nodes)
    eye = nodes.attrs["anat"]["eye"]
    rows[tile] = {"group": k["group"], "design": k["design"], "seed": k["seed"], "caliber": eye["caliber"], "faz_radius": eye["faz_radius"],
                  "all_1.2": sum(c["radius_mm"] == 1.2 for c in cs), "ge15_1.2": sum(c["radius_mm"] == 1.2 and c["lumen_um"] >= 15 for c in cs), "ge20_1.2": sum(c["radius_mm"] == 1.2 and c["lumen_um"] >= 20 for c in cs),
                  "ge25_1.2": sum(c["radius_mm"] == 1.2 and c["lumen_um"] >= 25 for c in cs), "ge20_0.6": sum(c["radius_mm"] == 0.6 and c["lumen_um"] >= 20 for c in cs), "ge20_0.45": sum(c["radius_mm"] == 0.45 and c["lumen_um"] >= 20 for c in cs),
                  "ge15_0.8": sum(c["radius_mm"] == 0.8 and c["lumen_um"] >= 15 for c in cs)}
(HERE / "work" / "panel_eyes.json").write_text(json.dumps(rows, indent=1) + "\n")
for g in ("T0", "rule A", "rule B"):
    mine = [r for r in rows.values() if r["group"] == g]
    print(g, {q: "%.2f +- %.2f" % (np.mean([r[q] for r in mine]), np.std([r[q] for r in mine], ddof=1)) for q in ("caliber", "faz_radius", "all_1.2", "ge15_1.2", "ge20_1.2", "ge25_1.2", "ge15_0.8", "ge20_0.6", "ge20_0.45")})
