"""Independent check: the colleagues' OWN code path for one cell, run under my watch of every file it opens.

    python -I -B v_their_cell.py TEST K DRAW INIT

fd_core.few_labels_dev() is called as the queue's job calls it, in a root of my own (FEW_DEV_ROOT = verify/out/their_root,
with a byte-for-byte copy of the addendum), so that the cell is trained again and its record lands there, not in
few_dev/runs. My audit hook (v_machine.Watch) writes down every file opened and every folder listed below the folders
of the real sets and would refuse a test file before it is opened. The record is then held against the one in
few_dev/runs, field by field. The queue's lock is taken first; one thread; no weight is written by their code.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import v_common as c  # noqa: E402
import v_machine as m  # noqa: E402

test, k, draw, init = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
what = f"their code path, {test} k{k} d{draw} {init}"
root = c.OUT / "their_root"
(root / "runs").mkdir(parents=True, exist_ok=True)
if not (root / "addendum.md").exists():
    shutil.copyfile(c.ADDENDUM, root / "addendum.md")
assert c.sha256(root / "addendum.md") == c.sha256(c.ADDENDUM)
name = c.record_name(test, k, draw, init)
mine_path = root / "runs" / f"{name}.json"
if mine_path.exists():
    mine_path.unlink()  # a record of an earlier call of this script: the cell is to be trained, not read back
os.environ.update(m.THREAD_ENV)
os.environ["FEW_DEV_ROOT"] = str(root)
watch = m.Watch(refuse=True)
held = m.lock(what)
try:
    waited = m.wait_free(what)
    t0 = time.time()
    sys.path.insert(0, str(c.FEW / "code"))
    import fd_core  # noqa: E402  (theirs; loads PyTorch and installs their guards)
    import fd_paths  # noqa: E402

    assert fd_paths.ROOT == root.resolve() and not fd_paths.STRICT and fd_paths.RUNS == root.resolve() / "runs"
    rec = fd_core.few_labels_dev(test, k, draw, init)
    seconds = time.time() - t0
finally:
    m.unlock(held)
ref = json.loads((c.RUNS / f"{name}.json").read_text())
prim = c.PRIMARY[test]
worst = 0.0
for a, b in zip(rec["per_image"], ref["per_image"]):
    assert a["sid"] == b["sid"]
    worst = max([worst] + [abs(a[key] - b[key]) for key in a if key != "sid"])
worst_w = 0.0
for a, b in zip(rec["wider_grid"]["per_image"], ref["wider_grid"]["per_image"]):
    worst_w = max([worst_w] + [abs(a[key] - b[key]) for key in a if key != "sid"])
same_fields = [key for key in ("threshold", "select_score", "loss_first", "loss_last", "steps", "lr", "seed", "crop", "batch", "n_train", "n_select", "n_test", "train_ids", "trained_on",
                               "scored_ids", "threshold_at_end_of_grid", "init_weights", "addendum_sha256", "code_sha256")
               if rec.get(key) == ref.get(key)]
differ = [key for key in ("threshold", "select_score", "loss_first", "loss_last", "steps", "lr", "seed", "crop", "batch", "n_train", "n_select", "n_test", "train_ids", "trained_on", "scored_ids",
                          "threshold_at_end_of_grid", "init_weights", "addendum_sha256", "code_sha256") if rec.get(key) != ref.get(key)]
rep = watch.report()
out = {"cell": {"test": test, "k": k, "draw": draw, "init": init}, "written_utc": m.utc(), "waited_for_a_free_machine_s": round(waited, 1), "seconds_with_pytorch": round(seconds, 1),
       "nice": os.nice(0), "score_now": rec["summary"][prim]["mean"], "score_record": ref["summary"][prim]["mean"],
       "largest_difference_of_any_score_of_any_image": worst, "wider_grid_largest_difference": worst_w, "wider_grid_threshold": [rec["wider_grid"]["threshold"], ref["wider_grid"]["threshold"]],
       "highest_output": [rec["output_check"]["highest_output"], ref["output_check"]["highest_output"]], "fields_equal": same_fields, "fields_that_differ": differ,
       "files_opened_below_the_real_sets": rep["opened"], "folders_listed_below_the_real_sets": rep["listed"], "refused_by_my_watch": rep["refused"],
       "weight_files_in_my_root": sorted(str(p) for p in root.rglob("*.pt"))}
(c.OUT / f"their_cell__{test}__k{k}__d{draw}__{init}.json").write_text(json.dumps(out, indent=1))
print(f"{m.utc()} {what}: score now {out['score_now']:.6f}, record {out['score_record']:.6f}; largest difference of any score of any image {worst:.2e} (wider grid {worst_w:.2e}); "
      f"fields that differ: {differ or 'none'}; opened below the real sets: {rep['opened']}; listed: {rep['listed'] or 'nothing'}; refused by my watch: {rep['refused'] or 'nothing'}; "
      f"{seconds:.0f} s, waited {waited:.0f} s", flush=True)
