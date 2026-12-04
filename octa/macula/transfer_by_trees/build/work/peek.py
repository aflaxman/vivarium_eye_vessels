"""A look at the records while the queue runs: one line per record (no result is formed here; the tables are tt_tables.py)."""
import glob
import json
import sys

T = "/tmp/claude-0/-home-user-vivarium-eye-vessels/28a2be2f-090e-5814-8dfb-a0235383170b/scratchpad/octa/macula/transfer_by_trees/build"
for p in sorted(glob.glob(T + "/runs/tbt__*.json"), key=lambda q: (json.load(open(q))["test_set"], json.load(open(q))["seed"], q)):
    r = json.load(open(p))
    k = r["primary"]
    o = r["output_check"]
    print(p.split("/")[-1][9:-5].ljust(52), "r1 %.4f thr %-5g%s| r2 %.4f thr %-5g%s| sel %.4f | loss %.3f | marked %.4f (label %.4f) | ceiling %s top %.4f nothing %d | %d s" % (
        r["summary"][k]["mean"], r["threshold"], "* " if r["threshold_at_end_of_grid"] else "  ", r["reading_2"]["summary"][k]["mean"], r["reading_2"]["threshold"],
        "* " if r["reading_2"]["threshold_at_end_of_grid"] else "  ", r["select_score"], r["loss_last"], r["summary"]["pred_fraction"]["mean"], r["summary"]["label_fraction"]["mean"],
        o["ceiling"], o["highest_output"], o["pictures_with_nothing_marked"], r["train_time_s"]))
