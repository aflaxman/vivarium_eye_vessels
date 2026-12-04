"""A short view of a choose file: chosen labels and statistics, miss in SD (in SE).   run.sh show_choose.py FILE [labels]"""
import json
import sys

d = json.load(open(sys.argv[1]))
labs = sys.argv[2].split(",") if len(sys.argv) > 2 else d["labels"]
print(d["set"], d["kind"], "target", d["target"], d["pictures"], "pictures;", labs)
for stat, e in d["statistics"].items():
    cells = []
    for l in labs:
        f = e["forms"].get(l)
        cells.append("%+.2f (%+.1f)" % (f["in_sd"], f["in_se"]) if f and f.get("in_se") is not None and f.get("in_sd") is not None else "-")
    print("  %-18s %-9.4g sd %-8.3g| " % (stat, e["target_mean"], e["sd_real"]) + " | ".join(cells))
