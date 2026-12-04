"""Does a network taught a rule on simulated pictures mark, on REAL pictures, what the rule itself marks there?
Dice of the network's marks with the rule's marks (my implementation, held against the files before) and with the graders' label,
on the real training and validation parts. Numbers only."""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import myrules as mr, vlib as v
out = {}
def run(test, tags):
    samples = v.dev(test)
    rule = []
    for s in samples:
        img = 255.0 * s["image"].astype(float)
        if test == "giarratano":
            rule.append(mr.rule_all(img))
        else:
            thick, lines = mr.rule_svc(img, mr.front(img, s["valid"]), valid=s["valid"])
            rule.append(thick | lines)
    val = np.array([s["part"] == "val" for s in samples])
    for tag, seed in tags:
        rec = json.loads((v.RUNS_DEV / f"dev__sim__{tag}__{test}__unet__s{seed}.json").read_text())
        sd = v.read_weights(v.WEIGHTS / f"{tag}__{test}__unet__s{seed}.pt")
        rows = []
        for s, r in zip(samples, rule):
            p = v.predict(sd, s)
            valid = s["valid"] if s["valid"] is not None else np.ones(p.shape, bool)
            pred = (p >= rec["threshold"]) & valid
            f = float((r & valid).sum() / valid.sum())
            pred_same = (p >= np.quantile(p[valid], 1.0 - f)) & valid  # the network made to mark as much as the rule marks on this picture
            rows.append((v.dice(pred, r & valid), v.dice(pred, s["target"] & valid), v.dice(r & valid, s["target"] & valid), v.dice(pred_same, r & valid),
                         float(pred.sum() / valid.sum()), f))
        a = np.array(rows)
        out[f"{tag}__{test}__s{seed}"] = {k: dict(dev=float(a[:, i].mean()), training_part=float(a[~val, i].mean()), validation_part=float(a[val, i].mean()))
                                          for i, k in enumerate(("network_with_rule", "network_with_graders", "rule_with_graders", "network_with_rule_at_the_rules_amount", "network_marks", "rule_marks"))}
        print(tag, test, seed, {k: round(x["dev"], 4) for k, x in out[f"{tag}__{test}__s{seed}"].items()}, flush=True)
run("rose1_svc", [("g1_units_svc", 0), ("r2_units_all_svc", 0), ("g1_sprouts_svc", 0)])
run("giarratano", [("g1_units_svc", 0), ("r2_units_all_svc", 0), ("g1_sprouts_svc", 0)])
(v.OUT / "net_vs_rule.json").write_text(json.dumps(out, indent=1))
