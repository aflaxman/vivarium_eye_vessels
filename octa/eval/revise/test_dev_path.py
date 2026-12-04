"""Functional test of the development mode in a SHADOW copy of the evaluation folder (OCTA_EVAL_ROOT), with tiny trainings.

1. A set that the test mode trained (the earlier simulator, Giarratano): the development record comes from the saved
   weights; its numbers are set beside the checker's own scoring of the same weights (check/out/dev_split_proxy.log).
2. A small set first seen by the development mode (the checker's fake set, 40 steps): trained once, weights saved;
   the test mode then scores the saved weights, and that record is compared, image by image, with a run that
   trains the same network for the test part directly.
3. A second seed in the development mode; the tables pool the two.
"""
import json, os, sys
from pathlib import Path
import numpy as np
assert "shadow" in os.environ.get("OCTA_EVAL_ROOT", ""), "run with OCTA_EVAL_ROOT set to the shadow folder"
REAL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REAL / "code"))
import datasets, experiments as ex, paths, report, report_dev, simset, train

assert "shadow" in str(paths.RUNS)
kre = paths.SIMSETS / "kreitner2024"
rec = ex.simulated(kre, "kreitner", "giarratano", "unet", part="dev")
p = rec["primary"]
print("1. dev record from saved weights:", rec["name"], "Dice %.4f" % rec["summary"]["dice"]["mean"], "clDice %.4f" % rec["summary"]["cldice"]["mean"],
      "n", rec["n_test"], "steps", rec["steps"], "train_time_s", rec["train_time_s"], "from", rec["weights_from_run"], "(checker: Dice 0.837 +- 0.033, clDice 0.869, n = 30)")
assert train.record_path(rec["name"]).parent.name == "runs_dev"
assert [r["sid"] for r in rec["per_image"]] == datasets.SPLITS["giarratano"]["train"] + datasets.SPLITS["giarratano"]["val"]

fake = REAL / "check" / "out" / "fakesets" / "fake_ok"
ex.STEPS_SIM = 40
a = ex.simulated(fake, "tiny", "giarratano", "unet", part="dev")
print("2. dev record of a new set (trained):", a["name"], "Dice %.4f" % a["summary"]["dice"]["mean"], "train_time_s %.1f" % a["train_time_s"], "steps", a["steps"])
b = ex.simulated(fake, "tiny", "giarratano", "unet", part="test")
print("   test record from the saved weights:", b["name"], "Dice %.4f" % b["summary"]["dice"]["mean"], "train_time_s", b["train_time_s"], "from", b.get("weights_from_run"))
info = datasets.INFO["giarratano"]
tr, _ = simset.load(fake, info, "train"); va, _ = simset.load(fake, info, "val")
c = train.run_and_score("zz_direct_test_run", info, "unet", tr, va, datasets.load("giarratano", "test"), 40, ex.LR_SCRATCH, 0, {"stage": "probe"})
same = [x["dice"] for x in b["per_image"]] == [x["dice"] for x in c["per_image"]] and b["threshold"] == c["threshold"]
print("   the same as a run that trains for the test part directly:", same, "(largest difference %.2e)" % max(abs(x["dice"] - y["dice"]) for x, y in zip(b["per_image"], c["per_image"])))
train.record_path("zz_direct_test_run").unlink()
a1 = ex.simulated(fake, "tiny", "giarratano", "unet", seed=1, part="dev")
print("3. second seed:", a1["name"], "Dice %.4f" % a1["summary"]["dice"]["mean"])
ex.filter_dev("giarratano", "vesselness"); ex.filter_dev("giarratano", "adaptive_threshold")
doc = report_dev.write()
print("\n".join(report_dev.comparison_lines(doc, "tiny")))
row = [r for r in doc["main"]["giarratano"]["rows"] if r.get("tag") == "tiny"][0]
means = [a["summary"]["dice"]["mean"], a1["summary"]["dice"]["mean"]]
assert row["seeds"] == [0, 1] and abs(row["scores"]["dice"]["mean"] - np.mean(means)) < 1e-12 and abs(row["scores"]["dice"]["sd"] - np.std(means, ddof=1)) < 1e-12
print("   pooled row: mean %.4f, sd over seeds %.4f, per seed %s" % (row["scores"]["dice"]["mean"], row["scores"]["dice"]["sd"], row["scores"]["dice"]["per_seed"]))
d = report.build()
t = [r for r in d["main"]["giarratano"]["rows"] if r.get("tag") == "tiny"]
print("   test tables: rows of the set:", [(r["method"], r["steps"], r["seeds"]) for r in t])
