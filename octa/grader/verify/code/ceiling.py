"""The two deep variants of block C: do their outputs end in a ceiling, and what does the reading 'at the graders' fraction' become?
My numpy network on the 30 real deep development pictures; numbers only."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import vlib as v
out = {}
samples = v.dev("rose1_dvc")
val = np.array([s["part"] == "val" for s in samples])
for tag, seed in (("g1l_units_dvc", 0), ("g1s_units_dvc", 0), ("g1_units_dvc", 0)):
    sd = v.read_weights(v.WEIGHTS / f"{tag}__rose1_dvc__unet__s{seed}.pt")
    rec = json.loads((v.RUNS_DEV / f"dev__sim__{tag}__rose1_dvc__unet__s{seed}.json").read_text())
    probs = [v.predict(sd, s) for s in samples]
    top = max(float(p[s["valid"]].max()) for p, s in zip(probs, samples))
    rows = []
    for p, s in zip(probs, samples):
        m = s["valid"]
        rows.append(dict(max=float(p[m].max()), at_top=float((p[m] >= top - 1e-6).mean()), within_0002=float((p[m] >= top - 0.002).mean()),
                         at_own=float((p[m] >= rec["threshold"]).mean()), label=float((s["target"] & m).sum() / m.sum()),
                         distinct_above_own=int(len(np.unique(p[m][p[m] >= rec["threshold"]])))))
    doc = {k: float(np.mean([r[k] for r in rows])) for k in rows[0]}
    doc["highest_output_any_picture"] = top
    doc["own_threshold"] = rec["threshold"]
    # scores at the ceiling: every pixel within 1e-6 of the top
    sc = [v.cl_scores((p >= top - 1e-6) & s["valid"], s["centre"] & s["valid"])["cl_f1"] for p, s in zip(probs, samples)]
    so = [v.cl_scores((p >= rec["threshold"]) & s["valid"], s["centre"] & s["valid"])["cl_f1"] for p, s in zip(probs, samples)]
    doc["cl_f1_at_the_ceiling"] = dict(dev=float(np.mean(sc)), val_part=float(np.mean(np.array(sc)[val])))
    doc["cl_f1_at_own_threshold"] = dict(dev=float(np.mean(so)), val_part=float(np.mean(np.array(so)[val])))
    out[tag] = doc
    print(tag, json.dumps({k: ({a: round(b, 4) for a, b in x.items()} if isinstance(x, dict) else round(x, 6)) for k, x in doc.items()}), flush=True)
(v.OUT / "ceiling.json").write_text(json.dumps(out, indent=1))
