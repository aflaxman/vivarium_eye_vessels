"""Labels of large vessels and the numbers of the table of section 4, eyes 6001 to 6008 (lobules and fitted share
the trees; lobules is used, and fitted for the rules with T3, which is the one rule that depends on the design).

    run.sh work/label_counts.py RULE [RULE ...]   -> work/label_counts2.json (the first run, without the superficial counts, is work/label_counts.json)
"""
import json, sys
import numpy as np
import twigs as T, eyes, labels
R2 = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/round2"
prefix = {"lobules": R2 + "/lobules/networks/{eye}_fovea3mm", "fitted": R2 + "/fitted/networks/{eye}_fovea3mm"}
rules = sys.argv[1:]
out = {}
for design in ("lobules", "fitted"):
    for eye_id in range(6001, 6009):
        net = T.load(prefix[design].format(eye=eye_id))
        eye = eyes.node_table(eye_id)
        for rule in (["T0"] + rules) if design == "lobules" else [r for r in rules if "T3" in r]:
            changed = T.apply(net, rule, eye)
            for cut in ((15.0, 18.0, 20.0) if rule == "T0" else (15.0,)):
                c = labels.counts(changed, eye, cut)
                out.setdefault(f"{design} {rule} labels at {cut:.0f}", {})[str(eye_id)] = c
        print(design, eye_id, flush=True)
json.dump(out, open("work/label_counts2.json", "w"), indent=1)
keys = ["crossings", "crossings_of_all_drawn", "crossings_with_lumens_that_overlap", "kept_length_mm_per_mm2", "below_length_mm_per_mm2", "dived_length_mm_per_mm2", "pathways_per_mm2_arterial", "pathways_per_mm2_venous", "bifurcations_all_branches_kept", "kept_across_1.2mm_arteries", "kept_across_1.2mm_veins", "bifurcations_all_branches_kept_and_superficial", "kept_superficial_across_1.2mm_arteries", "kept_superficial_across_1.2mm_veins"]
for name, block in out.items():
    print(f"{name:44s} " + " | ".join(f"{np.mean([v[k] for v in block.values()]):.2f} ± {np.std([v[k] for v in block.values()], ddof=1):.2f}" for k in keys))
